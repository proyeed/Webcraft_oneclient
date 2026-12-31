/* PX1: JJ's own Cloudflare Worker for Webcraft (free plan).
 *
 * What it does, for a Webcraft page that may run on a Chromebook with no local relay:
 *  - POST /fwd        allowlisted HTTPS forward with CORS, so PolyPlus reaches Polyfrost's API and data hosts,
 *                     which send no Access-Control-Allow-Origin (MSA1 forward contract, HANDOVER MSA1 section 5).
 *  - WS   /fwd/ws     allowlisted WebSocket bridge: the page names the target and the headers a browser WebSocket
 *                     cannot send (Authorization) in its first message; the Worker opens the upstream WebSocket
 *                     with them and then pipes frames both ways unchanged.
 *  - WS   /socket/    Webcraft's relay auth RPC ("socket-v1"), the Microsoft -> Xbox -> Minecraft sign-in steps
 *                     MSA1's local relay does today (/auth/device/start|poll, /auth/session, /auth/join,
 *                     /auth/certificates, /auth/skin, /auth/health). Stateless: the account blob lives in the
 *                     page's sealed vault and is sent back with each request. No game TCP (Wisp) is carried.
 *  - GET  /health     what Webcraft's Relays screen pings.
 *
 * Security (conservative):
 *  - Every request except /health and CORS preflight needs the per-deploy key PX1_KEY (wrangler secret):
 *    header x-relay-key, or ?token= on WebSocket URLs (a browser WebSocket cannot set headers). Wrong or
 *    missing key -> 401. Compared in constant time.
 *  - Callers' Origin must be absent (curl), "null" (the file:// page) or listed in ALLOW_ORIGINS.
 *  - Upstream hosts are a fixed allowlist (FWD_HOSTS for /fwd and /fwd/ws, AUTH_HOSTS for the sign-in steps);
 *    https/wss on port 443 only, no userinfo, redirects not followed. Everything else -> 403. Never an open proxy.
 *  - Nothing is logged or stored: no console call carries a URL, header, body or token, and there is no KV,
 *    D1, cache or Durable Object. Keep Workers Logs/observability off (wrangler.toml) because Cloudflare's own
 *    invocation logs would record request URLs, which carry ?token= on WebSockets.
 */

export const FWD_HOSTS = Object.freeze(["example.com", "plus.polyfrost.org", "data-v2.polyfrost.org", "polyfrost.org"]);
export const AUTH_HOSTS = Object.freeze([
  "login.microsoftonline.com", "login.live.com", "user.auth.xboxlive.com", "xsts.auth.xboxlive.com",
  "api.minecraftservices.com", "sessionserver.mojang.com", "textures.minecraft.net",
]);
const HOST_RE = /^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$/;

/* Refuses to serve at all if an allowlist was edited into something that is not a plain host list
   (a wildcard, an empty entry, an IP, a port, a scheme). A broken list fails closed with 500. */
export function allowlistProblem(lists = [FWD_HOSTS, AUTH_HOSTS]) {
  for (const list of lists) {
    if (!Array.isArray(list) || list.length === 0) return "allowlist is empty or not a list";
    for (const h of list) {
      if (typeof h !== "string" || !HOST_RE.test(h) || /^\d+(\.\d+)+$/.test(h)) return "allowlist entry is not a plain host name: " + JSON.stringify(h);
    }
  }
  return null;
}

const HOP = new Set(["host", "connection", "content-length", "transfer-encoding", "upgrade", "keep-alive", "te", "trailer",
  "proxy-authorization", "proxy-connection", "origin", "referer", "cookie", "accept-encoding", "x-relay-key",
  "cf-connecting-ip", "x-forwarded-for", "x-real-ip", "forwarded"]);
const RESP_KEEP = new Set(["content-type", "content-language", "cache-control", "etag", "last-modified", "date", "expires",
  "retry-after", "www-authenticate", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset"]);
const MAX_FWD_BODY = 8 * 1024 * 1024;
const MAX_WS_MESSAGE = 4 * 1024 * 1024;

/* ---------------------------------------------------------------- small helpers */
const te = new TextEncoder(), td = new TextDecoder();
export function b64(bytes) { let s = ""; for (let i = 0; i < bytes.length; i += 32768) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 32768)); return btoa(s); }
export function unb64(text) { const s = atob(text); const out = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i); return out; }
function sameKey(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || !b) return false;
  const x = te.encode(a), y = te.encode(b);
  if (x.length !== y.length) return false;
  let diff = 0;
  for (let i = 0; i < y.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}
function originOk(origin, env) {
  if (origin === null || origin === undefined || origin === "" || origin === "null") return true;
  const extra = String(env.ALLOW_ORIGINS || "").split(",").map(s => s.trim()).filter(Boolean);
  return extra.includes(origin);
}
function cors(origin) {
  return {
    "Access-Control-Allow-Origin": origin || "null",
    "Vary": "Origin",
    "Cache-Control": "no-store",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type,x-relay-key",
    "Access-Control-Max-Age": "600",
  };
}
function json(status, obj, origin, withCors = true) {
  const h = { "Content-Type": "application/json" };
  if (withCors) Object.assign(h, cors(origin)); else h["Cache-Control"] = "no-store";
  return new Response(JSON.stringify(obj), { status, headers: h });
}

/* One gate for every outbound request the Worker makes. */
export function upstreamTarget(url, schemes, hosts) {
  let u;
  try { u = new URL(String(url)); } catch { return { ok: false, reason: "bad url" }; }
  if (!schemes.includes(u.protocol)) return { ok: false, reason: "scheme not allowed" };
  if (u.username || u.password) return { ok: false, reason: "userinfo not allowed" };
  if (u.port !== "" && u.port !== "443") return { ok: false, reason: "port not allowed" };
  const host = u.hostname.toLowerCase();
  if (!hosts.includes(host)) return { ok: false, reason: "host not in the allowlist" };
  return { ok: true, url: u };
}
async function upstreamFetch(url, init, hosts = AUTH_HOSTS) {
  const t = upstreamTarget(url, ["https:"], hosts);
  if (!t.ok) throw new AuthError("upstream_denied", t.reason, 502);
  return fetch(t.url.toString(), Object.assign({ redirect: "manual" }, init));
}

/* ---------------------------------------------------------------- Microsoft / Minecraft sign-in (port of MSA1 msa1auth.py) */
export class AuthError extends Error { constructor(code, message, status) { super(message); this.code = code; this.status = status; } }
const BLOB_VERSION = 1, CONTRACT_VERSION = 2, SKEW_MS = 60000, MAX_BODY = 512 * 1024, MAX_SKIN = 256 * 1024;
const CLIENTS = {
  wispcraft: { client_id: "c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb", scope: "XboxLive.signin offline_access",
    devicecode: "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode",
    token: "https://login.microsoftonline.com/consumers/oauth2/v2.0/token", rps: "d=" },
  vex: { client_id: "00000000441cc96b", scope: "service::user.auth.xboxlive.com::MBI_SSL",
    devicecode: "https://login.live.com/oauth20_connect.srf", token: "https://login.live.com/oauth20_token.srf", rps: "t=" },
};
const XBL = "https://user.auth.xboxlive.com/user/authenticate";
const XSTS = "https://xsts.auth.xboxlive.com/xsts/authorize";
const MC_LOGIN = "https://api.minecraftservices.com/authentication/login_with_xbox";
const PROFILE = "https://api.minecraftservices.com/minecraft/profile";
const CERTS = "https://api.minecraftservices.com/player/certificates";
const JOIN = "https://sessionserver.mojang.com/session/minecraft/join";

async function readLimited(resp, limit) {
  const buf = new Uint8Array(await resp.arrayBuffer());
  if (buf.length > limit) throw new AuthError("upstream_invalid", "upstream response is too large", 502);
  return buf;
}
function parseJson(bytes) {
  if (!bytes.length) return {};
  try { const v = JSON.parse(td.decode(bytes)); return v && typeof v === "object" && !Array.isArray(v) ? v : { _value: v }; }
  catch { return { _raw: td.decode(bytes.subarray(0, 200)) }; }
}

/* Minecraft's signed SHA-1 hex (BigInteger(digest).toString(16)). */
export function mcHexDigest(d) {
  let n = 0n; for (const b of d) n = (n << 8n) | BigInt(b);
  const bits = BigInt(d.length * 8);
  if (d[0] & 0x80) n = n - (1n << bits);
  return n < 0n ? "-" + (-n).toString(16) : n.toString(16);
}
export async function serverHash(serverId, secret, der) {
  const id = new Uint8Array([...String(serverId)].map(c => c.charCodeAt(0) & 255));
  const all = new Uint8Array(id.length + secret.length + der.length);
  all.set(id, 0); all.set(secret, id.length); all.set(der, id.length + secret.length);
  return mcHexDigest(new Uint8Array(await crypto.subtle.digest("SHA-1", all)));
}
function derRead(buf, i) {
  const tag = buf[i]; let len = buf[i + 1]; i += 2;
  if (len & 0x80) { const k = len & 0x7f; len = 0; for (let j = 0; j < k; j++) len = len * 256 + buf[i + j]; i += k; }
  return { tag, body: buf.subarray(i, i + len), next: i + len };
}
function bytesToBig(b) { let n = 0n; for (const x of b) n = (n << 8n) | BigInt(x); return n; }
export function rsaPublicKey(der) {
  try {
    const spki = derRead(der, 0); if (spki.tag !== 0x30) throw 0;
    const alg = derRead(spki.body, 0); if (alg.tag !== 0x30) throw 0;
    const oid = [0x2a, 0x86, 0x48, 0x86, 0xf7, 0x0d, 0x01, 0x01, 0x01];
    if (!alg.body.join(",").includes(oid.join(","))) throw 0;
    const bits = derRead(spki.body, alg.next); if (bits.tag !== 0x03 || bits.body[0] !== 0) throw 0;
    const seq = derRead(bits.body.subarray(1), 0);
    const n = derRead(seq.body, 0), e = derRead(seq.body, n.next);
    const N = bytesToBig(n.body), E = bytesToBig(e.body);
    if (N.toString(2).length < 512 || E < 3n) throw 0;
    return { n: N, e: E };
  } catch { throw new AuthError("bad_request", "publicKey is not a base64 SPKI DER RSA key", 400); }
}
function modPow(b, e, m) { let r = 1n; b %= m; while (e > 0n) { if (e & 1n) r = r * b % m; b = b * b % m; e >>= 1n; } return r; }
export function rsaEncrypt(key, msg) {
  const k = Math.ceil(key.n.toString(2).length / 8);
  if (msg.length > k - 11) throw new AuthError("bad_request", "message too long for the key", 400);
  const ps = new Uint8Array(k - 3 - msg.length);
  for (let i = 0; i < ps.length; i++) { let v = 0; while (!v) v = crypto.getRandomValues(new Uint8Array(1))[0]; ps[i] = v; }
  const em = new Uint8Array(k); em[1] = 2; em.set(ps, 2); em[2 + ps.length] = 0; em.set(msg, 3 + ps.length);
  let c = modPow(bytesToBig(em), key.e, key.n), out = new Uint8Array(k);
  for (let i = k - 1; i >= 0; i--) { out[i] = Number(c & 255n); c >>= 8n; }
  return out;
}
function xstsReason(st, body) {
  const code = String(body.XErr || "");
  return ({
    "2148916233": "this Microsoft account has no Xbox profile -- create one at xbox.com first",
    "2148916235": "Xbox Live is not available in this account's country",
    "2148916236": "this account needs adult verification (South Korea)",
    "2148916237": "this account needs adult verification (South Korea)",
    "2148916238": "this is a child account and needs to be added to a family group",
    "2148916227": "this account was banned from Xbox Live",
  })[code] || body.Message || `XSTS refused the token (HTTP ${st})`;
}

export class Auth {
  constructor(flow = "wispcraft", clock = () => Date.now()) { this.c = CLIENTS[flow] || CLIENTS.wispcraft; this.flow = CLIENTS[flow] ? flow : "wispcraft"; this.clock = clock; }
  async form(url, fields) {
    const r = await upstreamFetch(url, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json" }, body: new URLSearchParams(fields).toString() });
    return [r.status, parseJson(await readLimited(r, MAX_BODY))];
  }
  async postJson(url, obj, bearer) {
    const h = { "Content-Type": "application/json", "Accept": "application/json" };
    if (bearer) h.Authorization = "Bearer " + bearer;
    const r = await upstreamFetch(url, { method: "POST", headers: h, body: obj === null ? "" : JSON.stringify(obj) });
    return [r.status, parseJson(await readLimited(r, MAX_BODY))];
  }
  async dispatch(path, body) {
    if (!body || typeof body !== "object" || Array.isArray(body)) body = {};
    const routes = {
      "/auth/device/start": b => this.deviceStart(b), "/auth/device/poll": b => this.devicePoll(b),
      "/auth/session": b => this.session(b), "/auth/join": b => this.join(b),
      "/auth/certificates": b => this.certificates(b), "/auth/skin": b => this.skin(b),
      "/auth/health": () => ({ ok: true, clientId: this.c.client_id, stateless: true, contract: CONTRACT_VERSION, flow: this.flow }),
    };
    const fn = Object.prototype.hasOwnProperty.call(routes, path) ? routes[path] : null;
    try {
      if (!fn) throw new AuthError("bad_path", "auth RPC path is not allowed", 400);
      return [200, await fn(body)];
    } catch (e) {
      if (e instanceof AuthError) return [e.status, { error: e.code, message: e.message }];
      return [502, { error: "upstream_unavailable", message: "upstream request failed (" + (e && e.name || "Error") + ")" }];
    }
  }
  async deviceStart() {
    const [st, r] = await this.form(this.c.devicecode, { client_id: this.c.client_id, scope: this.c.scope, response_type: "device_code" });
    if (st !== 200 || !r.device_code || !r.user_code) throw new AuthError("device_start_failed", r.error_description || r.error || `HTTP ${st}`, 502);
    const uri = r.verification_uri || "https://www.microsoft.com/link";
    return { deviceCode: r.device_code, userCode: r.user_code, verificationUri: uri,
      verificationUriComplete: uri + "?otc=" + encodeURIComponent(r.user_code),
      expiresIn: r.expires_in || 900, interval: r.interval || 5, message: r.message };
  }
  async devicePoll(body) {
    const dc = body.deviceCode;
    if (typeof dc !== "string" || !dc) throw new AuthError("bad_request", "deviceCode is required", 400);
    const [st, r] = await this.form(this.c.token, { client_id: this.c.client_id, device_code: dc, grant_type: "urn:ietf:params:oauth:grant-type:device_code" });
    if (st !== 200) {
      const err = r.error;
      if (err === "authorization_pending") return { status: "pending" };
      if (err === "slow_down") return { status: "pending", slowDown: true };
      if (err === "authorization_declined" || err === "access_denied") throw new AuthError("declined", "the user declined the sign-in", 403);
      if (err === "expired_token" || err === "code_expired") throw new AuthError("expired", "the device code expired; start again", 408);
      throw new AuthError("device_poll_failed", r.error_description || err || `HTTP ${st}`, 502);
    }
    if (!r.refresh_token || !r.access_token) throw new AuthError("upstream_invalid", "device token response omitted a token", 502);
    const mc = await this.xboxChain(r.access_token);
    const prof = await this.profile(mc.accessToken);
    return { status: "ok", account: this.blob(r.refresh_token, mc, prof), profile: { id: prof.id, name: prof.name } };
  }
  blob(rt, mc, prof) { return { v: BLOB_VERSION, msa: { refreshToken: rt }, mc: { accessToken: mc.accessToken, expiresAt: mc.expiresAt }, profile: { id: prof.id, name: prof.name } }; }
  async xboxChain(msaToken) {
    let [st, xbl] = await this.postJson(XBL, { Properties: { AuthMethod: "RPS", SiteName: "user.auth.xboxlive.com", RpsTicket: this.c.rps + msaToken }, RelyingParty: "http://auth.xboxlive.com", TokenType: "JWT" });
    if (st !== 200 || !xbl.Token) throw new AuthError("xbl_failed", `Xbox Live rejected the token (HTTP ${st})`, 502);
    let uhs; try { uhs = xbl.DisplayClaims.xui[0].uhs; } catch { throw new AuthError("xbl_failed", "Xbox Live returned no user hash", 502); }
    let [st2, xsts] = await this.postJson(XSTS, { Properties: { SandboxId: "RETAIL", UserTokens: [xbl.Token] }, RelyingParty: "rp://api.minecraftservices.com/", TokenType: "JWT" });
    if (st2 !== 200 || !xsts.Token) throw new AuthError("xsts_failed", xstsReason(st2, xsts), 403);
    let [st3, mc] = await this.postJson(MC_LOGIN, { identityToken: `XBL3.0 x=${uhs};${xsts.Token}` });
    if (st3 !== 200 || !mc.access_token) throw new AuthError("mc_login_failed", `Minecraft services said HTTP ${st3}`, 502);
    return { accessToken: mc.access_token, expiresAt: this.clock() + (parseInt(mc.expires_in, 10) || 86400) * 1000 };
  }
  async profile(mcToken) {
    const resp = await upstreamFetch(PROFILE, { method: "GET", headers: { Authorization: "Bearer " + mcToken, Accept: "application/json" } });
    const r = parseJson(await readLimited(resp, MAX_BODY)), st = resp.status;
    if (st === 404) throw new AuthError("no_profile", "this account does not own Minecraft: Java Edition", 403);
    if (st !== 200 || !r.id || !r.name) throw new AuthError("profile_failed", `HTTP ${st}`, 502);
    const skin = (r.skins || []).find(s => s && typeof s === "object" && s.state === "ACTIVE");
    return { id: r.id, name: r.name, skinUrl: skin ? skin.url : null, model: skin ? (skin.variant === "SLIM" ? "slim" : "classic") : null };
  }
  async ensure(account) {
    if (!account || typeof account !== "object" || account.v !== BLOB_VERSION) throw new AuthError("reauth_required", "no stored account; run the device flow", 401);
    const rt = (account.msa || {}).refreshToken;
    if (!rt) throw new AuthError("reauth_required", "no stored account; run the device flow", 401);
    const mc = account.mc || {}, prof = account.profile || {};
    if (mc.accessToken && prof.id && (parseInt(mc.expiresAt, 10) || 0) - SKEW_MS > this.clock()) return [account, mc.accessToken, { id: prof.id, name: prof.name }, false];
    const [st, r] = await this.form(this.c.token, { client_id: this.c.client_id, grant_type: "refresh_token", refresh_token: rt, scope: this.c.scope });
    if (st !== 200 || !r.access_token) throw new AuthError("reauth_required", r.error_description || "the refresh token is no longer valid", 401);
    const nmc = await this.xboxChain(r.access_token);
    const p = await this.profile(nmc.accessToken);
    const blob = this.blob(r.refresh_token || rt, nmc, p);
    return [blob, nmc.accessToken, blob.profile, true];
  }
  async session(body) { const [blob, , prof, refreshed] = await this.ensure(body.account); return { account: blob, profile: prof, expiresAt: blob.mc.expiresAt, refreshed }; }
  async join(body) {
    if (body.raw === true) return this.joinRaw(body);
    const sid = body.serverId, pk = body.publicKey;
    if (typeof sid !== "string" || sid.length > 20) throw new AuthError("bad_request", "serverId is required", 400);
    if (typeof pk !== "string" || !pk) throw new AuthError("bad_request", "publicKey (base64 DER) is required", 400);
    let der; try { der = unb64(pk); } catch { throw new AuthError("bad_request", "publicKey is not a base64 SPKI DER RSA key", 400); }
    const key = rsaPublicKey(der);
    const [blob, token, prof] = await this.ensure(body.account);
    const secret = crypto.getRandomValues(new Uint8Array(16));
    const h = await serverHash(sid, secret, der);
    const [st, r] = await this.postJson(JOIN, { accessToken: token, selectedProfile: prof.id, serverId: h });
    if (st !== 200 && st !== 204) throw new AuthError("join_failed", r.errorMessage || `sessionserver said HTTP ${st}`, 502);
    let vt = new Uint8Array(0);
    if (body.verifyToken) { try { vt = unb64(body.verifyToken); } catch { throw new AuthError("bad_request", "verifyToken is not base64", 400); } }
    return { account: blob, profile: prof, serverIdHash: h, sharedSecret: b64(secret), encryptedSharedSecret: b64(rsaEncrypt(key, secret)),
      encryptedVerifyToken: vt.length ? b64(rsaEncrypt(key, vt)) : null };
  }
  async joinRaw(body) {
    const sid = body.serverId;
    if (typeof sid !== "string" || !/^[A-Za-z0-9_-]{1,64}$/.test(sid)) throw new AuthError("bad_request", "serverId must be 1-64 letters, digits, '-' or '_'", 400);
    const [blob, token, prof] = await this.ensure(body.account);
    const want = String(body.selectedProfile || "").replace(/-/g, "").toLowerCase();
    if (want && want !== String(prof.id).replace(/-/g, "").toLowerCase()) throw new AuthError("profile_mismatch", "selectedProfile is not the signed-in account", 403);
    const [st, r] = await this.postJson(JOIN, { accessToken: token, selectedProfile: prof.id, serverId: sid });
    if (st !== 200 && st !== 204) throw new AuthError("join_failed", r.errorMessage || `sessionserver said HTTP ${st}`, st === 401 || st === 403 ? 403 : 502);
    return { account: blob, profile: prof, joined: true };
  }
  async certificates(body) {
    const [blob, token, prof] = await this.ensure(body.account);
    const [st, r] = await this.postJson(CERTS, null, token);
    if (st !== 200) throw new AuthError("certificates_failed", `HTTP ${st}`, 502);
    const kp = r.keyPair || {};
    return { account: blob, profile: prof, privateKey: kp.privateKey, publicKey: kp.publicKey, publicKeySignature: r.publicKeySignature,
      publicKeySignatureV2: r.publicKeySignatureV2, expiresAt: r.expiresAt, refreshedAfter: r.refreshedAfter };
  }
  async skin(body) {
    const [blob, token, prof] = await this.ensure(body.account);
    const p = await this.profile(token);
    let png = null;
    if (p.skinUrl) {
      let u; try { u = new URL(p.skinUrl); } catch { throw new AuthError("skin_failed", "bad skin URL", 502); }
      if (u.hostname !== "textures.minecraft.net") throw new AuthError("skin_failed", "skin URL is not on textures.minecraft.net", 502);
      u.protocol = "https:";
      const r = await upstreamFetch(u.toString(), { method: "GET" });
      const data = await readLimited(r, MAX_SKIN);
      if (r.status !== 200 || data[0] !== 0x89 || data[1] !== 0x50) throw new AuthError("skin_failed", `the skin download was not a PNG (HTTP ${r.status})`, 502);
      png = b64(data);
    }
    return { account: blob, profile: prof, skinPng: png, model: p.model };
  }
}

/* ---------------------------------------------------------------- routes */
async function handleFwd(request, origin) {
  const len = parseInt(request.headers.get("content-length") || "0", 10);
  if (len > MAX_FWD_BODY) return json(413, { error: "too_large" }, origin);
  let req;
  try { req = await request.json(); } catch { return json(400, { error: "bad_request", message: "body must be JSON {method,url,headers,bodyB64}" }, origin); }
  if (!req || typeof req !== "object") return json(400, { error: "bad_request" }, origin);
  const t = upstreamTarget(req.url, ["https:"], FWD_HOSTS);
  if (!t.ok) return json(403, { error: "forward_denied", message: t.reason }, origin);
  const method = String(req.method || "GET").toUpperCase();
  if (!["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"].includes(method)) return json(400, { error: "bad_method", message: "method not allowed" }, origin);
  const headers = {};
  for (const [k, v] of Object.entries(req.headers && typeof req.headers === "object" ? req.headers : {})) if (!HOP.has(String(k).toLowerCase())) headers[String(k)] = String(v);
  if (!Object.keys(headers).some(k => k.toLowerCase() === "user-agent")) headers["User-Agent"] = "Webcraft-PX1-proxy";
  let body;
  if (req.bodyB64) { try { body = unb64(String(req.bodyB64)); } catch { return json(400, { error: "bad_request", message: "bodyB64 is not base64" }, origin); } }
  if (body && (method === "GET" || method === "HEAD")) body = undefined;
  let resp;
  try { resp = await fetch(t.url.toString(), { method, headers, body, redirect: "manual" }); }
  catch (e) { return json(502, { error: "upstream_unavailable", message: e && e.name || "Error" }, origin); }
  const data = new Uint8Array(await resp.arrayBuffer());
  if (data.length > MAX_FWD_BODY) return json(502, { error: "upstream_too_large" }, origin);
  const keep = {};
  resp.headers.forEach((v, k) => { if (RESP_KEEP.has(k.toLowerCase())) keep[k.toLowerCase()] = v; });
  return json(200, { status: resp.status, headers: keep, bodyB64: b64(data) }, origin);
}

function wsPair() { const pair = new WebSocketPair(); return [pair[0], pair[1]]; }
function wsResponse(client, protocol) {
  const h = {}; if (protocol) h["Sec-WebSocket-Protocol"] = protocol;
  return new Response(null, { status: 101, webSocket: client, headers: h });
}
function pickProtocol(request, want) {
  const offered = String(request.headers.get("Sec-WebSocket-Protocol") || "").split(",").map(s => s.trim());
  return offered.includes(want) ? want : null;
}

function handleFwdWs(request) {
  const [client, server] = wsPair();
  server.accept();
  let upstream = null, opened = false, closed = false;
  const closeBoth = (code, reason) => {
    if (closed) return; closed = true;
    const c = code === 1000 || (code >= 3000 && code <= 4999) ? code : 1000;
    try { server.close(c, String(reason || "").slice(0, 120)); } catch {}
    try { upstream && upstream.close(c, String(reason || "").slice(0, 120)); } catch {}
  };
  const timer = setTimeout(() => { if (!opened) { try { server.send(JSON.stringify({ open: false, status: 408, message: "first message must arrive within 15 s" })); } catch {} closeBoth(1000, "timeout"); } }, 15000);
  server.addEventListener("message", async ev => {
    if (opened) {
      if (upstream) { try { upstream.send(ev.data); } catch { closeBoth(1000, "upstream send failed"); } }
      return;
    }
    if (upstream === false) return; // still opening
    upstream = false;
    let req;
    try { req = JSON.parse(typeof ev.data === "string" ? ev.data : td.decode(ev.data)); } catch { req = null; }
    if (!req || typeof req !== "object") { server.send(JSON.stringify({ open: false, status: 400, message: "first message must be {url, headers}" })); return closeBoth(1000, "bad first message"); }
    const t = upstreamTarget(req.url, ["wss:"], FWD_HOSTS);
    if (!t.ok) { server.send(JSON.stringify({ open: false, status: 403, message: t.reason })); return closeBoth(1000, "forward denied"); }
    const headers = { Upgrade: "websocket" };
    for (const [k, v] of Object.entries(req.headers && typeof req.headers === "object" ? req.headers : {})) {
      const lk = String(k).toLowerCase();
      if (!HOP.has(lk) && !lk.startsWith("sec-websocket")) headers[String(k)] = String(v);
    }
    const https = new URL(t.url.toString()); https.protocol = "https:";
    let resp;
    try { resp = await fetch(https.toString(), { headers, redirect: "manual" }); }
    catch (e) { server.send(JSON.stringify({ open: false, status: 502, message: e && e.name || "Error" })); return closeBoth(1000, "upstream unavailable"); }
    if (resp.status !== 101 || !resp.webSocket) {
      let text = ""; try { text = (await resp.text()).slice(0, 200); } catch {}
      server.send(JSON.stringify({ open: false, status: resp.status, message: text }));
      return closeBoth(1000, "upstream refused");
    }
    upstream = resp.webSocket;
    upstream.accept();
    upstream.addEventListener("message", e2 => { try { server.send(e2.data); } catch { closeBoth(1000, "page send failed"); } });
    upstream.addEventListener("close", e2 => closeBoth(e2.code, e2.reason));
    upstream.addEventListener("error", () => closeBoth(1011, "upstream error"));
    opened = true; clearTimeout(timer);
    server.send(JSON.stringify({ open: true, status: 101 }));
  });
  server.addEventListener("close", e => closeBoth(e.code, e.reason));
  server.addEventListener("error", () => closeBoth(1011, "page error"));
  return wsResponse(client, pickProtocol(request, "msa1-fwd-v1"));
}

function handleSocket(request, env) {
  const [client, server] = wsPair();
  server.accept();
  const auth = new Auth(env.AUTH_FLOW || "wispcraft");
  let wispStarted = false;
  server.addEventListener("message", async ev => {
    if (typeof ev.data === "string") {
      if (ev.data.length > MAX_WS_MESSAGE) return;
      let r; try { r = JSON.parse(ev.data); } catch { return; }
      if (!r || typeof r !== "object") return;
      const p = String(r.path || "");
      let st, body;
      if (p.startsWith("/auth/")) [st, body] = await auth.dispatch(p, r.body);
      else { st = 404; body = { error: "not_supported", message: "PX1 has no " + p.slice(0, 60) }; }
      try { server.send(JSON.stringify({ id: r.id, status: st, body })); } catch {}
      return;
    }
    /* Wisp v1 (game TCP) is not carried: answer CONTINUE once, then CLOSE every CONNECT with 0x48 (blocked). */
    const m = ev.data instanceof ArrayBuffer ? new Uint8Array(ev.data)
      : ArrayBuffer.isView(ev.data) ? new Uint8Array(ev.data.buffer, ev.data.byteOffset, ev.data.byteLength)
      : new Uint8Array(await new Response(ev.data).arrayBuffer());
    if (!wispStarted) { wispStarted = true; server.send(new Uint8Array([3, 0, 0, 0, 0, 128, 0, 0, 0])); }
    if (m.length >= 5 && m[0] === 1) server.send(new Uint8Array([4, m[1], m[2], m[3], m[4], 0x48]));
  });
  server.addEventListener("close", e => { try { server.close(1000, ""); } catch {} });
  return wsResponse(client, pickProtocol(request, "socket-v1"));
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    const origin = request.headers.get("Origin");
    const problem = allowlistProblem();
    if (problem) return json(500, { error: "allowlist_broken", message: problem }, null, false);
    if (!env.PX1_KEY || String(env.PX1_KEY).length < 24) return json(500, { error: "not_configured", message: "set the PX1_KEY secret (24+ characters)" }, null, false);
    if (!originOk(origin, env)) return json(403, { error: "origin_denied" }, null, false);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origin) });
    if (path.replace(/\/+$/, "") === "/health" && request.method === "GET")
      return json(200, { ok: true, webrtc: false, name: "PX1 proxy", auth: true }, origin);
    if (path.startsWith("/rtc/")) return json(404, { error: "no_webrtc" }, origin);
    const upgrade = (request.headers.get("Upgrade") || "").toLowerCase() === "websocket";
    const key = upgrade ? url.searchParams.get("token") : request.headers.get("x-relay-key");
    if (!sameKey(key || "", String(env.PX1_KEY))) return json(401, { error: "bad_key", message: "missing or wrong PX1 key" }, origin);
    const p = path.replace(/\/+$/, "");
    if (upgrade && p === "/socket") return handleSocket(request, env);
    if (upgrade && p === "/fwd/ws") return handleFwdWs(request);
    if (!upgrade && p === "/fwd" && request.method === "POST") return handleFwd(request, origin);
    return json(404, { error: "not_found" }, origin);
  },
};

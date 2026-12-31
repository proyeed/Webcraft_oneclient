// PX1 local test only: stands in for Microsoft, Xbox, Minecraft services, sessionserver, textures and
// Polyfrost's WebSocket, so the whole sign-in and WebSocket path can run without a real account.
// workerd routes every outbound fetch of the PX1 worker here (globalOutbound = "mock").
const J = (s, o) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json" } });
export default {
  async fetch(req) {
    const u = new URL(req.url), h = u.hostname, p = u.pathname;
    const body = req.method === "POST" ? await req.text() : "";
    const form = new URLSearchParams(body);
    if (h === "login.microsoftonline.com" && p.endsWith("/devicecode")) {
      if (form.get("client_id") !== "c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb") return J(400, { error: "unauthorized_client" });
      return J(200, { device_code: "DC-good", user_code: "ABCD1234", verification_uri: "https://www.microsoft.com/link", expires_in: 900, interval: 5 });
    }
    if (h === "login.microsoftonline.com" && p.endsWith("/token")) {
      if (form.get("grant_type") === "refresh_token") return form.get("refresh_token") === "RT-1" ? J(200, { access_token: "MSA-2", refresh_token: "RT-2" }) : J(400, { error: "invalid_grant" });
      if (form.get("device_code") === "DC-pending") return J(400, { error: "authorization_pending" });
      if (form.get("device_code") === "DC-good") return J(200, { access_token: "MSA-1", refresh_token: "RT-1" });
      return J(400, { error: "expired_token" });
    }
    if (h === "user.auth.xboxlive.com") {
      const j = JSON.parse(body); if (!/^d=MSA-\d$/.test(j.Properties.RpsTicket)) return J(401, {});
      return J(200, { Token: "XBL-1", DisplayClaims: { xui: [{ uhs: "UHS1" }] } });
    }
    if (h === "xsts.auth.xboxlive.com") { const j = JSON.parse(body); return j.Properties.UserTokens[0] === "XBL-1" ? J(200, { Token: "XSTS-1" }) : J(401, { XErr: 2148916233 }); }
    if (h === "api.minecraftservices.com" && p === "/authentication/login_with_xbox") {
      return JSON.parse(body).identityToken === "XBL3.0 x=UHS1;XSTS-1" ? J(200, { access_token: "MC-1", expires_in: 86400 }) : J(401, {});
    }
    if (h === "api.minecraftservices.com" && p === "/minecraft/profile") {
      if (req.headers.get("Authorization") !== "Bearer MC-1") return J(401, {});
      return J(200, { id: "0123456789abcdef0123456789abcdef", name: "JJtest", skins: [{ state: "ACTIVE", url: "http://textures.minecraft.net/texture/abc", variant: "CLASSIC" }] });
    }
    if (h === "api.minecraftservices.com" && p === "/player/certificates") {
      return req.headers.get("Authorization") === "Bearer MC-1" ? J(200, { keyPair: { privateKey: "PRIV", publicKey: "PUB" }, publicKeySignatureV2: "SIG", expiresAt: "2027-01-01" }) : J(401, {});
    }
    if (h === "sessionserver.mojang.com" && p === "/session/minecraft/join") {
      const j = JSON.parse(body);
      return j.accessToken === "MC-1" && j.selectedProfile === "0123456789abcdef0123456789abcdef" && j.serverId ? new Response(null, { status: 204 }) : J(403, { errorMessage: "Invalid token" });
    }
    if (h === "textures.minecraft.net") return new Response(new Uint8Array([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 1, 2]), { status: 200 });
    if (h === "plus.polyfrost.org" && p === "/websocket") {
      if ((req.headers.get("Upgrade") || "").toLowerCase() !== "websocket") return new Response("not ws", { status: 400 });
      const a = req.headers.get("Authorization");
      if (!a) return new Response("Authorization header was missing", { status: 401 });
      if (a !== "Bearer PP-good") return new Response("Authorization header was invalid", { status: 401 });
      const pair = new WebSocketPair(); const s = pair[1]; s.accept();
      s.addEventListener("message", e => s.send(typeof e.data === "string" ? "echo:" + e.data : e.data));
      s.send('{"type":"hello"}');
      return new Response(null, { status: 101, webSocket: pair[0] });
    }
    if (h === "plus.polyfrost.org" || h === "data-v2.polyfrost.org" || h === "polyfrost.org")
      return new Response("mock " + req.method + " " + h + p + " auth=" + (req.headers.get("Authorization") || "-") + " cookie=" + (req.headers.get("Cookie") || "-") + " body=" + body,
        { status: 200, headers: { "Content-Type": "text/plain", "Set-Cookie": "s=1", "ETag": "e1" } });
    return new Response("mock: unexpected host " + h, { status: 599 });
  },
};

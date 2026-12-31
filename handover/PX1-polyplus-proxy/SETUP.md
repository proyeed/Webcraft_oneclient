# Set up your own PolyPlus proxy (PX1) — for JJ

This puts a small program (a "Worker") on **your own free Cloudflare account**. Webcraft uses it so PolyPlus can reach Polyfrost and so you can sign in with your Microsoft account, from any computer, Chromebook included. Nothing has to run on your PC afterwards.

Kiro did not sign up or log in for you; the steps below are yours. It takes about 10 minutes. You only do it once.

What the proxy will and won't do:
- It only talks to Polyfrost (`plus.polyfrost.org`, `data-v2.polyfrost.org`, `polyfrost.org`) and to the Microsoft / Xbox / Minecraft sign-in servers. Anything else is refused.
- It only works for someone who has your secret key (the key is part of your proxy link — keep the link private, like a password).
- It keeps nothing: no logs, no saved tokens.
- It does not carry game traffic: joining servers works the same as now.

The code is in `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PX1-polyplus-proxy\worker\src\index.js`.

---

## Step 1 — Make your secret key (on your PC)

Open **PowerShell** and paste this. It prints a random key of 43 letters, digits, `-` and `_`:

```run-yourself
$b = New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); [Convert]::ToBase64String($b).Replace('+','-').Replace('/','_').TrimEnd('=')
```

Copy the key somewhere safe (a password manager is best). Below it is written as `YOUR_KEY`.

## Step 2 — Sign up for Cloudflare (free)

1. Go to [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up) and make an account with your email. No card is needed for the free plan.
2. Confirm your email.

Pick **one** of the two ways below to put the Worker online. Way A needs nothing installed and also works on a Chromebook. Way B uses Cloudflare's `wrangler` tool and needs Node.js on your PC.

## Step 3, Way A — Paste it in the Cloudflare dashboard (no install)

1. In the dashboard, open **Workers & Pages** (left menu) → **Create** → **Create Worker**.
2. Name it `webcraft-px1` and press **Deploy** (it deploys a "Hello World" first; that's fine).
3. Press **Edit code**. Delete everything in the editor, then paste the whole content of `worker\src\index.js`. Press **Deploy**.
4. Go back to the Worker → **Settings** → **Variables and Secrets** → **Add**:
   - Type: **Secret**, Name: `PX1_KEY`, Value: `YOUR_KEY` → **Save / Deploy**.
5. Still in **Settings**, check **Observability / Logs** is **off** (it is off by default). Leave it off: those logs would record your proxy link.
6. Your Worker's address is shown at the top, like `https://webcraft-px1.<your-name>.workers.dev`.

## Step 3, Way B — Deploy with wrangler (PC with Node.js)

Node.js is not installed on your PC right now. If you want this way, install the LTS version from [nodejs.org](https://nodejs.org) first. Then in PowerShell:

```run-yourself
cd "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PX1-polyplus-proxy\worker"
npx wrangler login
```

A browser page opens: sign in to Cloudflare and press **Allow**. Then:

```run-yourself
npx wrangler secret put PX1_KEY
```

Paste `YOUR_KEY` when it asks and press Enter. Then:

```run-yourself
npx wrangler deploy
```

It prints your address, like `https://webcraft-px1.<your-name>.workers.dev`.

## Step 4 — Check it works

Open `https://webcraft-px1.<your-name>.workers.dev/health` in Chrome. You should see:

```
{"ok":true,"webrtc":false,"name":"PX1 proxy","auth":true}
```

If you see `not_configured`, the secret `PX1_KEY` is missing or shorter than 24 characters — redo step 3.4 (Way A) or `wrangler secret put` (Way B).

## Step 5 — Give the proxy link to Webcraft (no rebuild)

Your **proxy link** is your Worker address plus `/?key=` plus your key:

```
https://webcraft-px1.<your-name>.workers.dev/?key=YOUR_KEY
```

Open your Webcraft page (the PX1 preview or later), click the address bar, and add `#px1=` and your proxy link to the end, then press Enter. Example:

```
file:///C:/Users/JJ/Desktop/Webcraft/webcraft-v31-preview-b93-32-px1-lithium.html#px1=https://webcraft-px1.<your-name>.workers.dev/?key=YOUR_KEY
```

Webcraft saves it in that browser and removes it from the address bar right away. The Console shows `[PX1] proxy set to https://webcraft-px1.<your-name>.workers.dev/ (key stored, not shown)`. Do this once per browser (once on your PC, once on your Chromebook). To remove it later, open the page with `#px1=` and nothing after it.

## Step 6 — Sign in and use PolyPlus

1. In the lobby, the "Welcome to OneClient" card asks you to accept the Terms of Service and Privacy Policy. **You** press **Agree** (or Decline — then PolyPlus stays offline, as on a PC).
2. Open **Profile** → **Microsoft** → **Link Microsoft Account**. It shows a code; open [microsoft.com/link](https://www.microsoft.com/link), type the code, sign in on Microsoft's page and accept. Your password is only ever typed on Microsoft's page.
3. Profile then shows **Linked as <your Minecraft name>**. PolyPlus signs in by itself and connects (friends, party, chat, cosmetics).

If the Link button says a relay must be selected first, pick any relay in **Relays** (the one you already use for servers); the sign-in still goes to your PX1 proxy.

## Free plan limits

100,000 requests a day and a short CPU time per request. One player uses a few hundred requests a day, so you will not get near it. Cloudflare does not charge you on the free plan; if you ever hit the limit the proxy just stops answering until the next day.

## If you want to change or remove it

- New key: make a new one (step 1), set it again (step 3.4 or `wrangler secret put PX1_KEY`), then redo step 5 in each browser.
- Remove: in the dashboard, Worker → **Settings** → **Delete**. Webcraft then works as before (PolyPlus offline).

# Nebius proxy Worker — deploy guide

This Cloudflare Worker is the only place the Nebius API key lives.
The static page (`../index.html`) calls it; the browser never sees the key.

## 1. Get a Nebius Token Factory key

1. Sign up at <https://tokenfactory.nebius.com/> (account creation is yours to do).
2. Redeem the Merry Shipmas promo: code `SHIPMAS50` for $50 free credits
   (playbook says no card required for the promo — verify on the signup page).
3. Create an API key in the console. Keep it out of git, chat, and screenshots.

## 2. Deploy the Worker

```bash
npm install -g wrangler        # or: npx wrangler ...
wrangler login                 # your Cloudflare account

cd worker
wrangler deploy nebius-proxy.js --name moppet-guard-ai --compatibility-date 2026-12-01
```

## 3. Set the secret (never hardcode it)

```bash
wrangler secret put NEBIUS_API_KEY --name moppet-guard-ai
# paste the key when prompted
```

Optional vars:

```bash
# different model (default: meta-llama/Llama-3.3-70B-Instruct)
wrangler deploy nebius-proxy.js --name moppet-guard-ai --var NEBIUS_MODEL:<model-id>
# tighten CORS to your GitHub Pages origin instead of *
wrangler deploy nebius-proxy.js --name moppet-guard-ai --var ALLOWED_ORIGIN:https://xsean2020.github.io
```

## 4. Smoke-test

```bash
curl -X POST https://moppet-guard-ai.<your-subdomain>.workers.dev/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Plan my morning in three bullet points"}'
# expect: {"reply":"..."}
```

## 5. Wire the page

In `../index.html`, set the CONFIG constant at the top:

```js
apiEndpoint: "https://moppet-guard-ai.<your-subdomain>.workers.dev/chat",
```

Redeploy GitHub Pages. The sandbox mode bar should switch from
"Demo mode" to "Live AI connected — replies powered by Nebius Token Factory".

## Notes

- Rate limit: 20 requests/minute/IP, in-memory per isolate (see code comment —
  a speed bump, not a hard quota).
- Input is capped at 500 chars; replies at 300 tokens. The $50 promo credit
  is plenty for hackathon traffic at this size.
- If the key ever leaks: revoke it in the Nebius console first, then
  `wrangler secret put` the new one. Never commit `.env` or keys.

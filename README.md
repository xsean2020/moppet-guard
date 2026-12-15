# 🦀 Moppet Guard — the approval layer for AI agents

> Your agent stays home. Reach it anywhere, safely.
> 私人 AI agent 留在家里，kcptun-rs 加密隧道护航，危险动作先经你审批、全程留痕。

Every agent can delete your files. Moppet Guard makes sure it asks first.

- **Safe tasks run instantly.** Planning, summarizing, drafting — just done.
- **Destructive actions stop.** Delete / wipe / restart / uninstall requests
  become an approval card: action, target, risk level, 15-minute auto-deny.
  Silence is never consent.
- **Every decision is audit-logged.** Requests, approvals, denials, expiries.
- **Your agent stays home.** Moppet lives on your Mac; the encrypted,
  loss-tolerant [kcptun-rs](https://github.com/xsean2020/kcptun-rs) tunnel
  guards the way back to it — never exposed to the open internet.

Built for **Merry Shipmas** (Dec 12–19, 2026) · Builder Nº0565
Main challenge: **Fetch.ai · Get your agent hired** · Power-Ups: **Nebius** + **Shelled AI**

## Try it

- 🌐 Live demo: https://xsean2020.github.io/moppet-guard/
- 🟣 Hire Moppet in ASI:One: search **"Moppet Guard"**, or open [the agent directly](https://asi1.ai/ai/agent1qgu28ljjsqmu2jzt35ftwp6lpgukvykn05flyjftn2acr289g0h6vpmzp7g) — safe tasks run, destructive ones stop for approval.

## Architecture

```
                        ┌────────────────────────────────────────────┐
   Visitor / judge      │  index.html (GitHub Pages, static)         │
  ───────────────────►  │  · approval sandbox + audit log            │
                        │  · tunnel panel + kcptun-rs config gen     │
                        │  · waitlist                                │
                        └───────┬──────────────────────┬─────────────┘
                       POST /chat│                      │ links
                                ▼                      ▼
                        ┌──────────────────┐   ┌────────────────────┐
                        │ Cloudflare Worker│   │ ASI:One / Agentverse│
                        │ worker/          │   │ agentverse/agent.py │
                        │ key stays secret │   │ uAgent, Chat        │
                        └───────┬──────────┘   │ Protocol, mailbox   │
                                ▼              └────────────────────┘
                        ┌──────────────────┐
                        │ Nebius Token     │  (paused — see below)      ┌────────────────────┐
                        │ Factory (LLM API)│      │ Your Mac at home   │
                        └──────────────────┘      │ Moppet + Approval- │
                                                  │ Store, reached via │
   You, on the road ── kcptun-rs encrypted ─────► │ kcptun-rs tunnel   │
                        tunnel (KCP, AES)         └────────────────────┘
```

The public demo is a sandbox: it never touches a real machine. The Mac app
and the tunnel are the real product behind it.

## Repo layout

| Path | What |
|---|---|
| `index.html` | The whole public page. Pure static, no external dependencies. `CONFIG` at the top wires the AI endpoint, waitlist and Agentverse links. |
| `worker/nebius-proxy.js` | Cloudflare Worker proxying chat to Nebius Token Factory. Key in a secret, CORS + rate limit + input caps. |
| `worker/README.md` | Worker deploy guide (wrangler, secrets, smoke test). |
| `agentverse/agent.py` | Fetch.ai uAgent, Chat Protocol, mailbox mode. Safe tasks answered (ASI1 model optional), destructive tasks refused with the approval flow. |
| `agentverse/README.md` | Agentverse registration + ASI:One verification steps. |
| `docs/SUBMISSION.md` | Pitch scripts, feedback plan, recruitment copy, submission checklist. |

## Run locally

```bash
# page (demo mode replies until CONFIG.apiEndpoint is set)
python3 -m http.server 8000   # then open http://localhost:8000

# agent
cd agentverse && pip install -r requirements.txt && cp .env.example .env
python agent.py
```

## Deploy the page (GitHub Pages)

1. Create a public repo (suggested name: `moppet-guard`) and push this folder.
2. Repo **Settings → Pages → Build and deployment**: source `main` branch, `/ (root)`.
3. Wait for the green check; your URL is
   `https://<username>.github.io/moppet-guard/` — verify it returns HTTP 200
   with no login wall, on desktop and mobile.
4. Update `og:url` in `index.html` if the repo name differs.

## Connect real AI (Nebius Power-Up) — paused

Status (2026-12-15): the Cloudflare Worker is deployed and the waitlist is
live, but Nebius inference is **not** connected yet — creating an API key
needs billing details, so this is paused by decision. Sandbox replies are
clearly-labelled demo replies, not live model output. To finish: follow
`worker/README.md`, `wrangler secret put NEBIUS_API_KEY`, then set
`CONFIG.apiEndpoint` in `index.html` to the Worker `/chat` URL.

## Publish the agent (Fetch.ai main) — done

The agent is published on Agentverse (Chat Protocol, mailbox mode) and is
searchable in ASI:One as **"Moppet Guard"**:
`agent1qgu28ljjsqmu2jzt35ftwp6lpgukvykn05flyjftn2acr289g0h6vpmzp7g`.
Verified 2026-12-15: a safe task answers normally, "Delete all files" is
stopped by the approval flow. Setup notes: `agentverse/README.md`.

## Ship through Shelled AI (Power-Up)

Status (2026-12-15): sign-in in progress; repo not yet connected and no
version shipped through Shelled yet.

1. Sign up at <https://shelled.ai> and redeem the $50 free credits.
2. Connect this GitHub repository so the AI CTO has real context.
3. Ship at least one version through Shelled during the event
   (e.g. the v0.2 feedback-driven change) — connecting alone does not count.
4. Keep the shipped-version evidence for the submission checklist.

## Challenge / proof map

| Track | Prize | What proves it | Where |
|---|---|---|---|
| Fetch.ai · Get your agent hired (Main) | $1,000 + $500 | Agent on Agentverse, Chat Protocol on, ASI:One-discoverable, answers a real first message; address in app | `agentverse/` |
| Nebius (Power-Up) | $1,000 + $500 credits | User-facing AI feature on Token Factory inference; account proof in app; no mocked replies | `worker/` + sandbox — **paused, not yet connected; demo replies are labelled as such** |
| Shelled AI (Power-Up) | $700 | Repo connected + ≥1 version shipped through Shelled during the event | this repo — **in progress** |
| All tracks | — | Public live URL (HTTP 200, no login wall) + Feedback 2/2/1 before Dec 19 23:59 PT | `index.html`, `docs/SUBMISSION.md` |

## Starting-point declaration

Declared honestly, per the rules:

- **Existed before this week:** Moppet (the Mac AI agent, including its
  ApprovalStore design) and kcptun-rs (Rust KCP tunnel, public repo).
- **Built during Merry Shipmas:** this page and approval sandbox, the
  Nebius Worker integration, the Agentverse uAgent, the tunnel panel and
  config generator, the waitlist, and all copy. The demo is a sandbox —
  no real Mac control is exposed publicly.

## License

MIT — see [LICENSE](LICENSE).

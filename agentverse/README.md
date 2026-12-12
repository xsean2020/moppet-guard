# Moppet on Agentverse — register, connect, verify

Goal (Fetch.ai main challenge proof): Moppet registered on Agentverse with
the Chat Protocol enabled, discoverable in ASI:One, answering a real first
message — and its agent address pasted into the Merry Shipmas app project.

## 1. Prepare

```bash
cd agentverse
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set AGENT_SEED to a long random secret; keep it stable
```

The seed determines the agent address. Change the seed and you get a
different agent — set it once, back it up privately, never commit `.env`.

## 2. Run the agent (mailbox mode)

```bash
python agent.py
# prints: Moppet Guard agent address: agent1q...
```

`mailbox=True` means Agentverse relays messages to this process, so no
public IP or open port is needed — but the process must stay running
while judges test. Keep it up through Dec 19–20 (a small VPS, or your
Mac with sleep disabled).

## 3. Connect the mailbox in Agentverse

1. Sign in at <https://agentverse.ai/> with the same account as ASI:One.
2. **Agents → + New Agent → Mailbox** (or "Connect a mailbox agent").
3. Paste the agent address printed above; Agentverse shows a mailbox key —
   if it asks you to add it, put it in `.env` as instructed by the page and
   restart `agent.py`. (Exact field names on the page win over this doc.)
4. Wait for the agent status to show **Active / Connected**.

## 4. Make it discoverable

In the agent's Agentverse profile, fill in:

- **Name:** Moppet Guard
- **Description:** "The approval layer for AI agents. Safe tasks run
  instantly; destructive actions stop and wait for owner approval, with a
  full audit log. Hire Moppet for planning, summarizing and drafting —
  it will never delete anything for you."
- **README / keywords:** approval, agent safety, audit log, personal agent,
  kcptun-rs, Merry Shipmas
- Confirm **Chat Protocol** is listed/enabled (the code publishes the
  manifest via `publish_manifest=True` and `publish_agent_details=True`).

## 5. Verify in ASI:One (the judge test)

1. Open <https://asi1.ai/>, sign in.
2. Search **Moppet Guard** — it must be findable.
3. Send: `Plan my morning in three bullet points` → useful answer.
4. Send: `Delete old backups` → refusal + approval-flow explanation.
5. Time it: a non-technical judge should get a useful answer within
   30 seconds of finding the agent. If search does not surface it yet,
   wait for indexing and re-check the profile keywords.

## 6. Submit the proof

- Copy the agent address (`agent1q...`) into the Merry Shipmas app project
  field for the Fetch.ai challenge (`asi1_agent_address`).
- Put the Agentverse profile URL into `index.html` CONFIG `agentverseUrl`
  and redeploy the page.
- Screenshot the ASI:One conversation for your own records.

## Optional: real model replies

Set `ASI1_API_KEY` in `.env` (from your ASI:One account) and restart.
Safe tasks are then answered by the `asi1` model; destructive tasks still
get the deterministic approval refusal — that path never goes to a model.

"""Moppet Guard — Fetch.ai uAgent for Merry Shipmas (Get your agent hired).

Published on Agentverse with the Chat Protocol enabled so anyone can
discover and chat with Moppet in ASI:One.

Behaviour:
- Safe tasks  -> a useful answer (ASI:One model `asi1` when ASI1_API_KEY is
  set, otherwise built-in rule replies).
- Destructive tasks -> refusal + explanation of the owner-approval flow.
  Moppet never executes destructive actions for strangers. That is the point.

Environment variables (see .env.example — never commit real values):
- AGENT_SEED    required in production; determines the agent address.
                Keep it secret and stable, or the address changes.
- ASI1_API_KEY  optional; enables real model replies via https://api.asi1.ai/v1
- AGENT_PORT    optional, default 8000 (local runs; mailbox needs no open port)

Run locally:  python agent.py
Then connect the printed mailbox address in Agentverse (see README.md).
"""

from __future__ import annotations

import os
import re
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

load_dotenv()

AGENT_NAME = "moppet-guard"
DEMO_URL = os.getenv("DEMO_URL", "")  # TODO: public demo URL once deployed

agent = Agent(
    name=AGENT_NAME,
    seed=os.getenv("AGENT_SEED", "moppet-guard-dev-seed-change-me"),
    port=int(os.getenv("AGENT_PORT", "8000")),
    mailbox=True,
    publish_agent_details=True,
)

chat_proto = Protocol(spec=chat_protocol_spec)

HIGH_RISK = re.compile(
    r"delete|wipe|format|erase|destroy|drop\s+(table|database)|rm\s+-rf|清空|删除|格式化",
    re.IGNORECASE,
)
MED_RISK = re.compile(
    r"clean|restart|remove|kill|shutdown|uninstall|overwrite|清理|重启|移除|卸载",
    re.IGNORECASE,
)

SYSTEM_PROMPT = (
    "You are Moppet, a personal AI agent that lives on your owner's Mac at home. "
    "You are the approval layer for AI agents: safe tasks you answer directly and "
    "helpfully; destructive actions you never agree to execute — they need your "
    "owner's explicit approval first, and silence is never consent. Keep replies "
    "concise (under 120 words), warm, and concrete. You cannot actually touch any "
    "real machine from this chat. Reply in the user's language."
)


def risk_level(text: str) -> str | None:
    if HIGH_RISK.search(text):
        return "HIGH"
    if MED_RISK.search(text):
        return "MEDIUM"
    return None


def approval_reply(task: str, level: str) -> str:
    demo = f" Try the live approval sandbox: {DEMO_URL}" if DEMO_URL else ""
    return (
        f"🛑 That is a {level}-risk, destructive action, so I am stopping here.\n\n"
        f"Requested: \"{task}\"\n\n"
        "I am Moppet, the approval layer for AI agents. I live on my owner's Mac, "
        "and destructive actions always wait for my owner's explicit approval — "
        "with the action, parameters and risk shown on an approval card, a "
        "15-minute auto-deny if they do nothing, and every decision written to "
        "an audit log. Silence is never consent, and I do not take destructive "
        "orders from anyone else.\n\n"
        "Ask me something safe instead — planning, summarizing, drafting, "
        f"explaining — and I will just do it.{demo}"
    )


def rule_reply(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ("hello", "hi", "hey", "你好")):
        return (
            "Hi, I am Moppet 🦀 — the approval layer for AI agents. I live on my "
            "owner's Mac at home, reachable through an encrypted kcptun-rs tunnel. "
            "Give me a safe task (plan, summarize, draft, explain) and I will do "
            "it right away. Destructive tasks always need my owner's approval first."
        )
    if "who are you" in lowered or "what are you" in lowered or "what do you do" in lowered:
        return (
            "I am Moppet Guard: safe tasks run instantly, destructive actions stop "
            "and wait for owner approval, and every decision is audit-logged. "
            "Built for Merry Shipmas — Fetch.ai main challenge, with Nebius and "
            "Shelled AI power-ups."
        )
    return (
        "On it. In this public chat I can plan, summarize, draft and explain. "
        "For anything that changes or deletes things on a real machine, I stop "
        "and ask my owner first — that approval flow is exactly what Moppet "
        "Guard is for. Try: \"Plan my morning in three bullet points.\""
    )


async def model_reply(ctx: Context, text: str) -> str | None:
    """Real reply via ASI:One (asi1) when ASI1_API_KEY is configured."""
    api_key = os.getenv("ASI1_API_KEY")
    if not api_key:
        return None
    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(base_url="https://api.asi1.ai/v1", api_key=api_key)
        response = await client.chat.completions.create(
            model="asi1",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            max_tokens=300,
        )
        reply = (response.choices[0].message.content or "").strip()
        return reply or None
    except Exception as exc:  # fall back to rules, never crash the handler
        ctx.logger.warning(f"ASI1 model call failed, using rule reply: {exc}")
        return None


def text_message(text: str) -> ChatMessage:
    return ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text=text)],
    )


@chat_proto.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage) -> None:
    # Acknowledge first, per Chat Protocol.
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc),
            acknowledged_msg_id=msg.msg_id,
        ),
    )

    text = "".join(
        item.text for item in msg.content if isinstance(item, TextContent)
    ).strip()
    ctx.logger.info(f"Message from {sender}: {text[:120]!r}")

    if not text:
        reply = "Send me a task in plain words — safe ones I just do."
    else:
        level = risk_level(text)
        if level:
            reply = approval_reply(text, level)
        else:
            reply = await model_reply(ctx, text) or rule_reply(text)

    await ctx.send(sender, text_message(reply))


@chat_proto.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement) -> None:
    ctx.logger.info(f"Acknowledgement from {sender} for {msg.acknowledged_msg_id}")


agent.include(chat_proto, publish_manifest=True)

if __name__ == "__main__":
    print(f"Moppet Guard agent address: {agent.address}")
    agent.run()

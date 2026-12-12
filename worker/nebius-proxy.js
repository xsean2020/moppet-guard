// Moppet Guard — Nebius Token Factory proxy (Cloudflare Worker)
//
// Why a proxy: the Nebius API key must never reach the browser.
// The static page POSTs {message} here; this Worker calls Nebius
// Token Factory (OpenAI-compatible) and returns {reply}.
//
// Secrets / vars (set via wrangler, NEVER hardcode):
//   NEBIUS_API_KEY  (secret, required)
//   NEBIUS_MODEL    (var, optional, default below)
//   ALLOWED_ORIGIN  (var, optional, default "*" — tighten to your Pages origin)

const DEFAULT_MODEL = "meta-llama/Llama-3.3-70B-Instruct";
const NEBIUS_URL = "https://api.tokenfactory.nebius.com/v1/chat/completions";
const MAX_MESSAGE_CHARS = 500;
const RATE_LIMIT_PER_MINUTE = 20;

// NOTE: in-memory rate limiting. Cloudflare Workers are stateless across
// isolates/regions, so this Map only throttles within one isolate. It is a
// speed bump against casual abuse, not a hard quota. For production, use
// Cloudflare Rate Limiting rules or Durable Objects.
const hits = new Map(); // ip -> {count, windowStart}

function rateLimited(ip) {
  const now = Date.now();
  const entry = hits.get(ip);
  if (!entry || now - entry.windowStart >= 60_000) {
    hits.set(ip, { count: 1, windowStart: now });
    return false;
  }
  entry.count += 1;
  return entry.count > RATE_LIMIT_PER_MINUTE;
}

const SYSTEM_PROMPT = [
  "You are Moppet, a personal AI agent that lives on your owner's Mac at home.",
  "You are the approval layer for AI agents: safe tasks you answer directly and helpfully;",
  "destructive actions (deleting, wiping, restarting, uninstalling, overwriting) you NEVER",
  "agree to execute — you explain that they need your owner's explicit approval first and",
  "that silence is never consent. Keep replies concise (under 120 words), warm, and concrete.",
  "This is a public sandbox demo: you cannot actually touch any real machine, and you should",
  "say so if asked. Reply in the same language the user wrote in."
].join(" ");

function corsHeaders(env) {
  return {
    "Access-Control-Allow-Origin": env.ALLOWED_ORIGIN || "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type"
  };
}

function json(env, status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", ...corsHeaders(env) }
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(env) });
    }
    if (url.pathname !== "/chat" || request.method !== "POST") {
      return json(env, 404, { error: "POST /chat only" });
    }
    if (!env.NEBIUS_API_KEY) {
      return json(env, 500, { error: "NEBIUS_API_KEY secret is not configured" });
    }

    const ip = request.headers.get("CF-Connecting-IP") || "unknown";
    if (rateLimited(ip)) {
      return json(env, 429, { error: "Rate limit: try again in a minute" });
    }

    let message;
    try {
      const body = await request.json();
      message = typeof body.message === "string" ? body.message.trim() : "";
    } catch {
      return json(env, 400, { error: "Body must be JSON: {message}" });
    }
    if (!message) return json(env, 400, { error: "message is empty" });
    if (message.length > MAX_MESSAGE_CHARS) {
      return json(env, 400, { error: `message too long (max ${MAX_MESSAGE_CHARS} chars)` });
    }

    let upstream;
    try {
      upstream = await fetch(NEBIUS_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${env.NEBIUS_API_KEY}`
        },
        body: JSON.stringify({
          model: env.NEBIUS_MODEL || DEFAULT_MODEL,
          messages: [
            { role: "system", content: SYSTEM_PROMPT },
            { role: "user", content: message }
          ],
          max_tokens: 300,
          temperature: 0.7
        })
      });
    } catch (err) {
      return json(env, 502, { error: "Could not reach Nebius Token Factory" });
    }

    if (!upstream.ok) {
      // Do not leak upstream body (may echo request details); status is enough.
      return json(env, 502, { error: `Nebius upstream error (HTTP ${upstream.status})` });
    }

    let data;
    try {
      data = await upstream.json();
    } catch {
      return json(env, 502, { error: "Nebius returned invalid JSON" });
    }
    const reply = data?.choices?.[0]?.message?.content?.trim();
    if (!reply) return json(env, 502, { error: "Nebius returned an empty reply" });

    return json(env, 200, { reply });
  }
};

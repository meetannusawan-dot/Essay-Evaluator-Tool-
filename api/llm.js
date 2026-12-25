// Server function: the only place that talks to the AI model.
// The API key lives in an environment variable, so teachers never see it.
//
//   PROVIDER          "gemini" (default, free key from aistudio.google.com) or "anthropic"
//   GEMINI_API_KEY    your Google AI Studio key        (if PROVIDER=gemini)
//   GEMINI_MODEL      default "gemini-3.5-flash"
//   ANTHROPIC_API_KEY your Anthropic key               (if PROVIDER=anthropic)
//   ANTHROPIC_MODEL   default "claude-sonnet-5-5"

const PROVIDER = (process.env.PROVIDER || "gemini").toLowerCase();

// Pull a JSON object out of the model's reply (it sometimes wraps it in ``` fences)
function extractJSON(text) {
  const clean = text.replace(/```json|```/g, "");
  const start = clean.indexOf("{"), end = clean.lastIndexOf("}");
  if (start === -1 || end === -1) throw new Error("The model didn't return JSON.");
  return JSON.parse(clean.slice(start, end + 1));
}

// Google retires models from time to time, so try the newest first and fall back if one is gone.
const GEMINI_MODELS = [process.env.GEMINI_MODEL, "gemini-3.5-flash", "gemini-3.5-flash-lite"].filter(Boolean);
const gone = (status, msg) => status === 404 || /no longer available|not found|not supported/i.test(msg || "");
// Busy or rate-limited: worth waiting a moment and trying again, then trying the next model
const busy = (status, msg) => status === 429 || status === 503 || /high demand|overloaded|unavailable|try again later|resource.?exhausted/i.test(msg || "");
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function callGemini(prompt, json, search) {
  const key = (process.env.GEMINI_API_KEY || "").trim().replace(/^["']|["']$/g, "");
  if (!key) throw new Error("GEMINI_API_KEY is not set on the server.");
  const body = {contents: [{role: "user", parts: [{text: prompt}]}], generationConfig: {temperature: 0.3}};
  if (search) body.tools = [{google_search: {}}];                         // web search for fact checks
  else if (json) body.generationConfig.responseMimeType = "application/json";
  // Newer Gemini models "think" before answering; keep that short so a marking run finishes in time.
  body.generationConfig.thinkingConfig = {thinkingLevel: "low"};
  let lastError = "No Gemini model available";
  for (const model of [...new Set(GEMINI_MODELS)]) {
    // Give each model at most 45 seconds; if it's slower than that, move on to the next (faster) model
    const send = async () => {
      try {
        const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,
          {method: "POST", headers: {"Content-Type": "application/json", "x-goog-api-key": key}, body: JSON.stringify(body), signal: AbortSignal.timeout(45000)});
        return r;
      } catch (e) { return {ok: false, status: 503, json: async () => ({error: {message: `${model} timed out`}})}; }
    };
    let r = await send(), data = await r.json();
    if (!r.ok && /thinking/i.test(data.error?.message || "")) {             // model doesn't take this setting
      delete body.generationConfig.thinkingConfig; r = await send(); data = await r.json();
    }
    for (const wait of [2000]) {                                            // busy: wait and retry once
      if (r.ok || !busy(r.status, data.error?.message) || /timed out/.test(data.error?.message || "")) break;
      await sleep(wait); r = await send(); data = await r.json();
    }
    if (r.ok) {
      const text = (data.candidates?.[0]?.content?.parts || []).map(p => p.text || "").join("");
      return {text, model, searched: !!search};
    }
    lastError = data.error?.message || `Gemini error ${r.status}`;
    if (!gone(r.status, lastError) && !busy(r.status, lastError) && !/timed out/.test(lastError)) break;    // a real error: stop. Retired or busy: next model
  }
  throw new Error(lastError);
}

async function callAnthropic(prompt, json, search) {
  const key = (process.env.ANTHROPIC_API_KEY || "").trim().replace(/^["']|["']$/g, "");
  if (!key) throw new Error("ANTHROPIC_API_KEY is not set on the server.");
  const model = process.env.ANTHROPIC_MODEL || "claude-sonnet-5-5";
  const body = {model, max_tokens: 4000, temperature: 0.3, messages: [{role: "user", content: prompt}]};
  if (search) body.tools = [{type: "web_search_20250305", name: "web_search", max_uses: 3}];
  const send = b => fetch("https://api.anthropic.com/v1/messages", {method: "POST",
    headers: {"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}, body: JSON.stringify(b)});
  let r = await send(body), data = await r.json(), searched = !!search;
  if (!r.ok && search) {                       // if web search isn't available, answer without it
    delete body.tools; searched = false;
    r = await send(body); data = await r.json();
  }
  if (!r.ok) throw new Error(data.error?.message || `Anthropic error ${r.status}`);
  const text = (data.content || []).filter(b => b.type === "text").map(b => b.text).join("");
  return {text, model, searched};
}

// PROVIDER=mock gives fake answers, for testing the page without a key
function mockReply(prompt, json) {
  if (!json) return {text: prompt.split('"""')[1] || "essay", model: "mock", searched: false};
  if (prompt.startsWith("Check each factual claim")) return {text: '{"claims":[{"claim":"x","verdict":"correct","reason":"mock","url":""}]}', model: "mock", searched: true};
  const essay = prompt.split('"""')[1] || "";
  const quote = essay.trim().split(/\s+/).slice(0, 12).join(" ");
  const f = s => ({score: s, evidence: [quote], reasoning: "Mock reasoning.", counterfactual: "Add one specific example.", checks: [], claims: [{claim: "ChatGPT exists", type: "checkable", verdict: "correct"}]});
  const n = 3 + Math.floor(Math.random() * 2);
  return {text: JSON.stringify({language: "en", injection: false, follow: f(4), factual: f(5), creativity: f(n), novelty: f(3)}), model: "mock", searched: false};
}

export default async function handler(req, res) {
  // Open /api/llm in a browser to check the server's setup. Shows only the key's first 4 characters and length.
  if (req.method === "GET") {
    const key = (process.env.GEMINI_API_KEY || "").trim().replace(/^["']|["']$/g, "");
    let google = "not tested";
    if (key) {
      const r = await fetch("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1", {headers: {"x-goog-api-key": key}});
      google = r.ok ? "key accepted" : `rejected: ${(await r.json()).error?.message || r.status}`;
    }
    return res.status(200).json({provider: PROVIDER, models_tried_in_order: [...new Set(GEMINI_MODELS)],
      key_set: !!key, key_starts_with: key.slice(0, 4), key_length: key.length, google});
  }
  if (req.method !== "POST") return res.status(405).json({error: "Use POST"});
  try {
    const {prompt, json = false, search = false} = typeof req.body === "string" ? JSON.parse(req.body) : req.body;
    if (!prompt || prompt.length > 60000) return res.status(400).json({error: "Missing or too long prompt"});
    const out = PROVIDER === "mock" ? mockReply(prompt, json) : PROVIDER === "anthropic" ? await callAnthropic(prompt, json, search) : await callGemini(prompt, json, search);
    if (json) out.json = extractJSON(out.text);
    res.status(200).json(out);
  } catch (e) {
    res.status(500).json({error: String(e.message || e)});
  }
}

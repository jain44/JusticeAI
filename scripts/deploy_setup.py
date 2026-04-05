import os
import shutil
import json

root = r"c:\Users\jainam\Downloads\JusticeAI"
backend = os.path.join(root, "backend")
api_dir = os.path.join(root, "api")
os.makedirs(api_dir, exist_ok=True)

api_code = r"""import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import fetch from "node-fetch";
import path from "path";
import fs from "fs";
import { fileURLToPath } from "url";
import rateLimit from "express-rate-limit";

// When deployed on Vercel, vars and paths differ slightly.
dotenv.config();

const app = express();

let knowledgeBase = {};
try {
  const kbPath = path.join(process.cwd(), "knowledge_base.json");
  if (fs.existsSync(kbPath)) {
      knowledgeBase = JSON.parse(fs.readFileSync(kbPath, "utf8"));
  }
} catch(e) {
  console.error("Warning: knowledge_base.json error");
}

app.use(cors());
app.use(express.json());

const limiter = rateLimit({
  windowMs: 60 * 1000, 
  max: 100, 
  message: { error: "Too many requests from this IP, please try again in a minute." },
  standardHeaders: true,
  legacyHeaders: false,
});
app.use(limiter);

const analyzeHandler = async (req, res) => {
  try {
    const { problem, lang, category, city, applicantDetails, imageBase64 } = req.body;
    const userCity = city || (applicantDetails && applicantDetails.city) || "the user's city";

    let prompt;

    if (category === "RTI") {
      const d = applicantDetails || {};
      const hasProfile = !!(d.name);
      const name     = d.name    || '[Your Full Name]';
      const address  = [d.address, d.city, d.state].filter(Boolean).join(', ') || '[Your Full Address]';
      const pin      = d.pin     || '';
      const phone    = d.phone   || '[Your Phone Number]';
      const today    = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });

      prompt = `Draft a complete, ready-to-submit formal RTI application under the Right to Information Act, 2005.\n\n${hasProfile ? `APPLICANT DETAILS — use EXACTLY as provided, NO placeholder brackets:\nName: ${name}\nAddress: ${address}${pin ? ' - ' + pin : ''}\nPhone: ${phone}\nDate: ${today}` : `(No applicant profile provided — use generic [Your Name], [Your Address] placeholders where needed.)`}\n\nINFORMATION REQUESTED:\n${problem}\n\nFORMAT:\n- Address the letter To: The Public Information Officer of the relevant government department (identify from request)\n- Clear Subject line referencing RTI Act, 2005\n- Mention Section 6(1) for the request and 30-day response under Section 7(1)\n- At least 3 well-structured paragraphs\n- Close with applicant's name, address and phone (use the details above)\n${hasProfile ? '- CRITICAL: Fill ALL details from the profile above — zero [brackets] should remain in the final output' : ''}\n\nReturn ONLY the complete letter text. No JSON, no explanation, no code fences.`;
    } else {
      const categoryKnowledge = (category && knowledgeBase[category]) ? knowledgeBase[category].join("\\n- ") : "";
      prompt = `
You are a professional Indian legal assistant.

Analyse the user's problem and provide COMPLETE legal help.

IMPORTANT:- Always fill ALL fields- Never leave anything empty- Use real Indian laws

${categoryKnowledge ? `VERIFIED LEGAL KNOWLEDGE:\n- ${categoryKnowledge}` : ''}

Return ONLY valid JSON:
{
  "authority": "authority", "law": "law", "urgency": "Low", "timeline": "est",
  "rights": ["rights"], "contact": { "designation": "desig", "department": "dept", "email_or_link": "N/A" },
  "letter": "A highly detailed, formal complaint letter with AT LEAST 5-6 paragraphs...",
  "steps": [{"title": "s1", "desc": "d1"}], "precedents": [{"title": "ex", "outcome": "Won", "desc": "sum"}],
  "legalAidCentres": [{"name": "DLSA", "type": "Gov", "address": "in ${userCity}", "contact": "N/A"}]
}
Problem: ${problem}
Language: ${lang}
Category: ${category}
User's City: ${userCity}
Return ONLY JSON. No explanation.`;
    }

    const modelToUse = imageBase64 ? "llama-3.2-90b-vision-preview" : "llama-3.3-70b-versatile";
    let messageContent;
    if (imageBase64) {
      messageContent = [{ type: "text", text: prompt }, { type: "image_url", image_url: { url: imageBase64 } }];
    } else {
      messageContent = prompt;
    }

    const apiKey = process.env.GROQ_API_KEY;
    const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST", headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({ model: modelToUse, messages: [{ role: "user", content: messageContent }], temperature: 0.7, max_tokens: 4096 })
    });

    const data = await response.json();
    if (data.error) return res.status(500).json({ error: data.error.message || "API error" });
    const text = data.choices?.[0]?.message?.content || "";
    if (!text) return res.status(500).json({ error: "Empty AI response" });
    if (category === "RTI") return res.json({ letter: text });

    let cleanJson;
    try {
      const cleaned = text.replace(/```json\s*/g, "").replace(/```\s*/g, "");
      cleanJson = cleaned.match(/\{[\s\S]*\}/)[0];
    } catch (e) { return res.status(500).json({ error: "AI did not return valid JSON", raw: text }); }

    function repairJson(raw) {
      let result = ''; let inString = false; let escaped = false;
      for (let i = 0; i < raw.length; i++) {
        const ch = raw[i];
        if (escaped) { result += ch; escaped = false; continue; }
        if (ch === '\\' && inString) { escaped = true; result += ch; continue; }
        if (ch === '"') { inString = !inString; result += ch; continue; }
        if (inString) {
          if (ch === '\n') { result += '\\n'; continue; }
          if (ch === '\r') { result += '\\r'; continue; }
          if (ch === '\t') { result += '\\t'; continue; }
        }
        result += ch;
      }
      return result;
    }

    try {
      const repaired = repairJson(cleanJson);
      const parsed = JSON.parse(repaired);
      parsed._city = userCity !== "the user's city" ? userCity : null;
      return res.json(parsed);
    } catch (err) { return res.status(500).json({ error: "Invalid JSON", raw: cleanJson }); }
  } catch (error) { res.status(500).json({ error: "Error: " + error.message }); }
};

const chatHandler = async (req, res) => {
  try {
    const { messages, caseContext } = req.body;
    if (!messages) return res.status(400).json({ error: "No messages" });
    const systemPrompt = `You are JusticeAI...\nCase details: ${caseContext || ""}`;
    const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST", headers: { Authorization: `Bearer ${process.env.GROQ_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: "llama-3.3-70b-versatile", messages: [{ role: "system", content: systemPrompt }, ...messages], temperature: 0.5, max_tokens: 1024 })
    });
    const data = await response.json();
    if (data.error) return res.status(500).json({ error: data.error.message });
    const reply = data.choices?.[0]?.message?.content || "";
    res.json({ reply });
  } catch (error) { res.status(500).json({ error: "Failed to reply" }); }
};

app.post("/analyze", analyzeHandler);
app.post("/api/analyze", analyzeHandler);
app.post("/chat", chatHandler);
app.post("/api/chat", chatHandler);

export default app;
"""

with open(os.path.join(api_dir, "index.js"), "w", encoding="utf-8") as f:
    f.write(api_code)

pkg_path = os.path.join(backend, "package.json")
if os.path.exists(pkg_path):
    with open(pkg_path, "r", encoding="utf-8") as f:
        old_pkg = json.load(f)
    new_pkg = {
      "name": "justiceai",
      "version": "1.0.0",
      "type": "module",
      "dependencies": old_pkg.get("dependencies", {})
    }
    with open(os.path.join(root, "package.json"), "w", encoding="utf-8") as f:
        json.dump(new_pkg, f, indent=2)

vercel_config = {
  "rewrites": [
    { "source": "/analyze", "destination": "/api/index.js" },
    { "source": "/chat", "destination": "/api/index.js" }
  ]
}
with open(os.path.join(root, "vercel.json"), "w", encoding="utf-8") as f:
    json.dump(vercel_config, f, indent=2)

for file in [".env", "knowledge_base.json"]:
    src = os.path.join(backend, file)
    dst = os.path.join(root, file)
    if os.path.exists(src):
        shutil.copy(src, dst)

print("Vercel setup completed.")

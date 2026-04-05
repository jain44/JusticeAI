import dotenv from "dotenv";
import fetch from "node-fetch";
import fs from "fs";

dotenv.config({ path: '.env' });

async function test() {
    const prompt = `
You are a professional Indian legal assistant.

Analyse the user's problem and provide COMPLETE legal help.

IMPORTANT:- Always fill ALL fields- Never leave anything empty- Use real Indian laws
- For legalAidCentres, deduce the Indian district/state from the given Pincode and provide real local legal aid authorities (e.g. DLSA) near that region.

Return ONLY valid JSON:
{
  "authority": "authority", "law": "law", "urgency": "Low", "timeline": "est",
  "rights": ["rights"], "contact": { "designation": "desig", "department": "dept", "email_or_link": "N/A" },
  "letter": "A highly detailed, formal complaint letter with AT LEAST 5-6 paragraphs...",
  "steps": [{"title": "s1", "desc": "d1"}], "precedents": [{"title": "ex", "outcome": "Won", "desc": "sum"}],
  "legalAidCentres": [{"name": "DLSA", "type": "Gov", "address": "near 400059", "contact": "N/A"}]
}
Problem: I bought a phone worth ₹18,000. It stopped working after 3 days. The shopkeeper refuses to replace it.
Language: en
Category: Consumer Rights
User's Pincode: 400059
Return ONLY JSON. No explanation.`;

    const apiKey = process.env.GROQ_API_KEY;
    const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST", headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({ model: "llama-3.3-70b-versatile", messages: [{ role: "user", content: prompt }], temperature: 0.7, max_tokens: 4096 })
    });

    const data = await response.json();
    fs.writeFileSync("output.json", JSON.stringify(data, null, 2));
}

test().catch(console.error);

import fs from "fs";

function testRepair() {
    let raw = fs.readFileSync("output.json", "utf8");
    let jsonContent = JSON.parse(raw).choices[0].message.content;
    const cleaned = jsonContent.replace(/```json\s*/g, "").replace(/```\s*/g, "");
    let cleanJson = cleaned.match(/\{[\s\S]*\}/)[0];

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
        let repaired = repairJson(cleanJson);
        JSON.parse(repaired);
        console.log("PARSE SUCCESS!");
    } catch(e) {
        console.error("PARSE FAILED:", e.message);
        console.log("LAST 100 CHARS OF CLEANJSON:", cleanJson.slice(-100));
    }
}
testRepair();

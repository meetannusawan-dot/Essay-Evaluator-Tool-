// Run the tool on your own computer:  node dev-server.js   then open http://localhost:3000
// (Set GEMINI_API_KEY first, e.g.  export GEMINI_API_KEY=your_key )
import http from "node:http";
import {readFile} from "node:fs/promises";
import handler from "./api/llm.js";

const types = {".html": "text/html", ".woff2": "font/woff2", ".css": "text/css", ".js": "text/javascript", ".txt": "text/plain", ".csv": "text/csv", ".json": "application/json"};
http.createServer(async (req, res) => {
  if (req.url.startsWith("/api/llm")) {
    let body = ""; for await (const c of req) body += c;
    req.body = body ? JSON.parse(body) : {};
    res.status = code => { res.statusCode = code; return res; };
    res.json = obj => { res.setHeader("Content-Type", "application/json"); res.end(JSON.stringify(obj)); };
    return handler(req, res);
  }
  const path = req.url === "/" ? "/index.html" : req.url.split("?")[0];
  try {
    const file = await readFile(new URL("./public" + path, import.meta.url));
    res.setHeader("Content-Type", types[path.slice(path.lastIndexOf("."))] || "text/plain");
    res.end(file);
  } catch { res.statusCode = 404; res.end("Not found"); }
}).listen(3000, () => console.log("AI Essay Evaluator running at http://localhost:3000"));

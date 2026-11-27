"""
AI Job-Skill Extractor — Web version
Runs with Python standard library only. No pip install needed.

Usage:
  1. Double-click this file (or run: python web_app.py)
  2. Open browser: http://localhost:8000
  3. Paste your Zhipu API key, paste a job description, click Extract
"""
import json
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4-flash"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AI Job-Skill Extractor</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; max-width: 760px;
         margin: 30px auto; padding: 0 20px; color: #222; }
  h1 { font-size: 24px; }
  .sub { color: #666; margin-bottom: 24px; }
  label { display: block; font-weight: bold; margin: 14px 0 6px; }
  input, textarea { width: 100%; padding: 10px; font-size: 14px;
    border: 1px solid #ccc; border-radius: 6px; box-sizing: border-box; }
  textarea { height: 150px; resize: vertical; }
  button { margin-top: 16px; padding: 12px 24px; font-size: 15px;
    background: #2563eb; color: white; border: none; border-radius: 6px;
    cursor: pointer; }
  button:hover { background: #1d4ed8; }
  .result { margin-top: 24px; padding: 16px; background: #f1f5f9;
    border-radius: 8px; display: none; }
  .result h3 { margin-top: 0; }
  .skill { display: inline-block; background: #dbeafe; color: #1e40af;
    padding: 5px 12px; margin: 4px; border-radius: 16px; font-size: 14px; }
  .err { color: #dc2626; margin-top: 12px; }
  .note { font-size: 12px; color: #888; }
</style>
</head>
<body>
<h1>AI Job-Skill Extractor</h1>
<div class="sub">Paste a job description, and the AI extracts the required skills as a list.</div>

<label>Your Zhipu API Key</label>
<input type="password" id="key" placeholder="paste your API key here (not saved)">
<div class="note">Your key is used only for this request and is never stored.</div>

<label>Job Description</label>
<textarea id="jd" placeholder="Paste a job description here...">Assist in developing websites and software applications. Basic knowledge of HTML, CSS and JavaScript. Familiarity with Python or Java.</textarea>

<button onclick="extract()">Extract skills</button>

<div class="result" id="result">
  <h3>Extracted skills</h3>
  <div id="skills"></div>
</div>
<div class="err" id="err"></div>

<script>
function extract() {
  const key = document.getElementById('key').value.trim();
  const jd = document.getElementById('jd').value.trim();
  const err = document.getElementById('err');
  const result = document.getElementById('result');
  err.textContent = '';
  result.style.display = 'none';
  if (!key) { err.textContent = 'Please paste your API key first.'; return; }
  if (!jd) { err.textContent = 'Please paste a job description.'; return; }

  const prompt = 'Extract skill keywords from the job description below. Output ONLY JSON in this format: {"skills": ["skill1", "skill2"]}\\n\\nJob description:\\n' + jd;

  fetch('/extract', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({key: key, prompt: prompt})
  })
  .then(r => r.json())
  .then(data => {
    if (data.error) { err.textContent = 'Error: ' + data.error; return; }
    document.getElementById('skills').innerHTML =
      data.skills.map(s => '<span class="skill">' + s + '</span>').join('');
    result.style.display = 'block';
  })
  .catch(e => { err.textContent = 'Request failed: ' + e; });
}
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        key, prompt = body.get("key", ""), body.get("prompt", "")
        payload = {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            URL, data=data,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + key},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            text = result["choices"][0]["message"]["content"].strip()
            if text.startswith("```"):
                text = text[text.find("{"):text.rfind("}") + 1]
            skills = json.loads(text)["skills"]
            out = {"skills": skills}
        except Exception as e:
            out = {"error": str(e)}
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(out).encode("utf-8"))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Starting web app...")
    print("Open your browser: http://localhost:8000")
    print("Press Ctrl+C to stop.")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()

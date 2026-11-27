"""
AI Job-Skill Extractor v3 — skill gap analysis with match score
Runs with Python standard library only. No pip install needed.

Usage:
  1. Double-click this file (or run: python web_app.py)
  2. Open browser: http://localhost:8000
  3. Paste API key, a job description, and your own skills
  4. See match score, skills you have/missing, and what to learn first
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
<title>AI Job-Skill Gap Analyzer</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; max-width: 780px;
         margin: 30px auto; padding: 0 20px; color: #222; }
  h1 { font-size: 24px; }
  .sub { color: #666; margin-bottom: 24px; }
  label { display: block; font-weight: bold; margin: 14px 0 6px; }
  input, textarea { width: 100%; padding: 10px; font-size: 14px;
    border: 1px solid #ccc; border-radius: 6px; box-sizing: border-box; }
  textarea { height: 130px; resize: vertical; }
  button { margin-top: 16px; padding: 12px 24px; font-size: 15px;
    background: #2563eb; color: white; border: none; border-radius: 6px;
    cursor: pointer; }
  button:hover { background: #1d4ed8; }
  .result { margin-top: 24px; display: none; }
  .box { padding: 16px; border-radius: 8px; margin-bottom: 12px; }
  .have { background: #e8f5e9; }
  .missing { background: #fff3e0; }
  .box h3 { margin-top: 0; font-size: 16px; }
  .tag { display: inline-block; padding: 5px 12px; margin: 4px;
    border-radius: 16px; font-size: 14px; }
  .tag.have { background: #c8e6c9; color: #1b5e20; }
  .tag.miss { background: #ffe0b2; color: #e65100; }
  .err { color: #dc2626; margin-top: 12px; }
  .note { font-size: 12px; color: #888; }
  .score { text-align: center; padding: 20px; background: #e3f2fd;
    border-radius: 8px; margin-bottom: 16px; }
  .score .num { font-size: 44px; font-weight: bold; color: #1565c0; }
  .score .label { font-size: 14px; color: #555; }
  .priority { background: #f3e5f5; padding: 16px; border-radius: 8px;
    margin-top: 12px; }
</style>
</head>
<body>
<h1>AI Job-Skill Gap Analyzer</h1>
<div class="sub">Paste a job description and your own skills. See what you already have and what you need to learn.</div>

<label>Your Zhipu API Key</label>
<input type="password" id="key" placeholder="paste your API key here (not saved)">
<div class="note">Your key is used only for this request and is never stored.</div>

<label>Job Description</label>
<textarea id="jd" placeholder="Paste a job description here...">Assist in developing websites and software applications. Basic knowledge of HTML, CSS and JavaScript. Familiarity with Python or Java. Experience with Git is a plus.</textarea>

<label>Your skills (comma separated)</label>
<input type="text" id="mine" value="Python, C, Git, HTML" placeholder="e.g. Python, C, Git, HTML">

<button onclick="analyze()">Analyze gap</button>

<div class="result" id="result">
  <div class="score">
    <div class="num" id="score">0%</div>
    <div class="label">match with this job</div>
  </div>
  <div class="box have">
    <h3>Skills you already have</h3>
    <div id="have"></div>
  </div>
  <div class="box missing">
    <h3>Skills you need to learn</h3>
    <div id="missing"></div>
  </div>
  <div class="priority">
    <h3 style="margin-top:0;font-size:16px;">Learn these first</h3>
    <div id="priority"></div>
  </div>
</div>
<div class="err" id="err"></div>

<script>
function analyze() {
  const key = document.getElementById('key').value.trim();
  const jd = document.getElementById('jd').value.trim();
  const mine = document.getElementById('mine').value.trim();
  const err = document.getElementById('err');
  const result = document.getElementById('result');
  err.textContent = '';
  result.style.display = 'none';
  if (!key) { err.textContent = 'Please paste your API key first.'; return; }
  if (!jd) { err.textContent = 'Please paste a job description.'; return; }

  const prompt = 'Extract skill keywords from the job description below. Output ONLY JSON in this format: {"skills": ["skill1", "skill2"]}\\n\\nJob description:\\n' + jd;

  fetch('/analyze', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({key: key, prompt: prompt, mine: mine})
  })
  .then(r => r.json())
  .then(data => {
    if (data.error) { err.textContent = 'Error: ' + data.error; return; }
    document.getElementById('have').innerHTML =
      data.have.length ? data.have.map(s => '<span class="tag have">' + s + '</span>').join('') : '<i>None matched</i>';
    document.getElementById('missing').innerHTML =
      data.missing.length ? data.missing.map(s => '<span class="tag miss">' + s + '</span>').join('') : '<i>Nothing missing!</i>';
    document.getElementById('score').textContent = data.score + '%';
    document.getElementById('priority').innerHTML =
      data.priority.length ? data.priority.map((s, i) => '<span class="tag miss">' + (i+1) + '. ' + s + '</span>').join('') : '<i>Nothing to learn!</i>';
    result.style.display = 'block';
  })
  .catch(e => { err.textContent = 'Request failed: ' + e; });
}
</script>
</body>
</html>"""


def normalize(s):
    """Lowercase, strip spaces, for skill name comparison."""
    return s.strip().lower()


# Short skill names need exact match to avoid false positives:
# e.g. "C" must NOT match "CSS" or "JavaScript".
ALIASES = {
    "js": "javascript", "ts": "typescript",
    "py": "python", "html5": "html", "css3": "css",
    "node": "node.js", "reactjs": "react",
}


def skills_match(a, b):
    """Exact match only, with a small alias table. No substring matching."""
    a, b = normalize(a), normalize(b)
    if a == b:
        return True
    return ALIASES.get(a) == b or ALIASES.get(b) == a


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        key = body.get("key", "")
        prompt = body.get("prompt", "")
        mine_raw = body.get("mine", "")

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
            required = json.loads(text)["skills"]

            my_skills = [normalize(s) for s in mine_raw.split(",") if s.strip()]
            have, missing = [], []
            for skill in required:
                n = normalize(skill)
                # exact match with aliases (no substring -> avoids C matching CSS)
                if any(skills_match(skill, m) for m in my_skills):
                    have.append(skill)
                else:
                    missing.append(skill)
            total = len(required)
            score = round(len(have) / total * 100) if total else 0
            priority = missing[:3]
            out = {"have": have, "missing": missing,
                   "score": score, "priority": priority}
        except Exception as e:
            out = {"error": str(e)}
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(out).encode("utf-8"))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Starting web app v2 (skill gap analyzer)...")
    print("Open your browser: http://localhost:8000")
    print("Press Ctrl+C to stop.")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()

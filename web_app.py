"""
AI Job-Skill Gap Analyzer v4 — compare multiple jobs at once.
Runs with Python standard library only. No pip install needed.

Usage:
  1. Double-click this file (or run: python web_app.py)
  2. Open browser: http://localhost:8000
  3. Paste API key, several job descriptions (separated by ---), and your skills
  4. See the jobs ranked by match score — know which to apply first
"""
import json
import re
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4-flash"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AI Job Matcher</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; max-width: 820px;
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
  .note { font-size: 12px; color: #888; }
  .job { border: 1px solid #ddd; border-radius: 8px; padding: 16px;
    margin-bottom: 14px; background: #fafafa; }
  .job.best { border: 2px solid #2e7d32; background: #f1f8f2; }
  .job h3 { margin: 0 0 8px; font-size: 16px; }
  .score { font-size: 26px; font-weight: bold; color: #1565c0; }
  .badge { display: inline-block; background: #2e7d32; color: white;
    font-size: 11px; padding: 2px 8px; border-radius: 10px; margin-left: 8px; }
  .tag { display: inline-block; padding: 4px 10px; margin: 3px;
    border-radius: 14px; font-size: 13px; }
  .tag.have { background: #c8e6c9; color: #1b5e20; }
  .tag.miss { background: #ffe0b2; color: #e65100; }
  .err { color: #dc2626; margin-top: 12px; }
  .loading { color: #666; margin-top: 12px; }
</style>
</head>
<body>
<h1>AI Job Matcher</h1>
<div class="sub">Paste several job descriptions and your skills. The tool ranks the jobs by how well you match — so you know which to apply to first.</div>

<label>Your Zhipu API Key</label>
<input type="password" id="key" placeholder="paste your API key here (not saved)">
<div class="note">Your key is used only for these requests and is never stored.</div>

<label>Job descriptions (separate multiple jobs with a line containing --- )</label>
<textarea id="jd" placeholder="Paste one or more job descriptions. Put --- on its own line between jobs.">Assist in developing websites and software applications. Basic knowledge of HTML, CSS and JavaScript. Familiarity with Python or Java. Experience with Git is a plus.
---
Develop and maintain ESP32 firmware using C/C++ and ESP-IDF. Integrate radar modules through UART, I2C, SPI. Experience with embedded systems and Wi-Fi provisioning.</textarea>

<label>Your skills (comma separated)</label>
<input type="text" id="mine" value="Python, C, Git, HTML" placeholder="e.g. Python, C, Git, HTML">

<button onclick="match()" id="btn">Rank jobs</button>
<div class="loading" id="loading"></div>
<div id="results"></div>
<div class="err" id="err"></div>

<script>
function match() {
  const key = document.getElementById('key').value.trim();
  const jd = document.getElementById('jd').value.trim();
  const mine = document.getElementById('mine').value.trim();
  const err = document.getElementById('err');
  const results = document.getElementById('results');
  const loading = document.getElementById('loading');
  err.textContent = ''; results.innerHTML = '';
  if (!key) { err.textContent = 'Please paste your API key first.'; return; }
  if (!jd) { err.textContent = 'Please paste at least one job description.'; return; }

  const jds = jd.split(/\\n---\\n|\\n---\\s*\\n/).map(s => s.trim()).filter(s => s);
  loading.textContent = 'Analyzing ' + jds.length + ' job(s)... this may take a few seconds.';
  document.getElementById('btn').disabled = true;

  fetch('/match', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({key: key, jds: jds, mine: mine})
  })
  .then(r => r.json())
  .then(data => {
    loading.textContent = '';
    document.getElementById('btn').disabled = false;
    if (data.error) { err.textContent = 'Error: ' + data.error; return; }
    const jobs = data.jobs;
    results.innerHTML = jobs.map((j, i) => {
      const best = i === 0 ? ' best' : '';
      const badge = i === 0 ? '<span class="badge">BEST MATCH</span>' : '';
      const have = j.have.length ? j.have.map(s => '<span class="tag have">' + s + '</span>').join('') : '<i>none</i>';
      const miss = j.missing.length ? j.missing.map(s => '<span class="tag miss">' + s + '</span>').join('') : '<i>none</i>';
      return '<div class="job' + best + '">' +
        '<h3>Job ' + (i+1) + badge + '</h3>' +
        '<div class="score">' + j.score + '% match</div>' +
        '<div><b>You have:</b> ' + have + '</div>' +
        '<div><b>To learn:</b> ' + miss + '</div>' +
        '</div>';
    }).join('');
  })
  .catch(e => {
    loading.textContent = '';
    document.getElementById('btn').disabled = false;
    err.textContent = 'Request failed: ' + e;
  });
}
</script>
</body>
</html>"""


def normalize(s):
    return s.strip().lower()


ALIASES = {
    "js": "javascript", "ts": "typescript",
    "py": "python", "html5": "html", "css3": "css",
    "node": "node.js", "reactjs": "react",
}


def skills_match(a, b):
    """Word-boundary match: 'C' matches 'C/C++ programming' but not 'CSS'."""
    a, b = normalize(a), normalize(b)
    if a == b:
        return True
    if ALIASES.get(a) == b or ALIASES.get(b) == a:
        return True
    # Match only when the skill appears as a whole word (delimited by non-word chars)
    if re.search(r"\b" + re.escape(a) + r"\b", b):
        return True
    if re.search(r"\b" + re.escape(b) + r"\b", a):
        return True
    return False


def call_api(key, prompt):
    """Send one prompt to the LLM, return cleaned JSON text."""
    payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        URL, data=data,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    text = result["choices"][0]["message"]["content"].strip()
    if text.startswith("```"):
        text = text[text.find("{"):text.rfind("}") + 1]
    return text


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
        jds = body.get("jds", [])
        mine_raw = body.get("mine", "")
        my_skills = [normalize(s) for s in mine_raw.split(",") if s.strip()]

        jobs = []
        try:
            for jd in jds:
                if not jd.strip():
                    continue
                prompt = ('Extract skill keywords from the job description below. '
                          'Output ONLY JSON in this format: {"skills": ["skill1", "skill2"]}'
                          '\\n\\nJob description:\\n' + jd)
                text = call_api(key, prompt)
                required = json.loads(text)["skills"]
                have = [s for s in required if any(skills_match(s, m) for m in my_skills)]
                missing = [s for s in required if not any(skills_match(s, m) for m in my_skills)]
                score = round(len(have) / len(required) * 100) if required else 0
                jobs.append({"score": score, "have": have, "missing": missing})
            jobs.sort(key=lambda j: j["score"], reverse=True)
            out = {"jobs": jobs}
        except Exception as e:
            out = {"error": str(e)}

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(out).encode("utf-8"))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Starting web app v4 (multi-job matcher)...")
    print("Open your browser: http://localhost:8000")
    print("Press Ctrl+C to stop.")
    HTTPServer(("127.0.0.1", 8010), Handler).serve_forever()

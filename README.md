# AI Job Matcher

A web tool that analyzes multiple job descriptions at once, compares them with your skills, and ranks the jobs by match score — so you know which to apply to first.

## What it does

- Paste several job descriptions (separated by a line with `---`) and your own skills
- The app sends each job description to the Zhipu GLM API with a prompt
- The AI returns the required skills as structured JSON
- For each job, the tool shows:
  - A **match score** (percentage of required skills you have)
  - Skills you **already have** and skills you **need to learn**
- Jobs are **ranked by match score**, with the best match highlighted

## Tech stack

- Python 3 (standard library only — no extra packages needed)
- `http.server` for the web interface
- `urllib` for REST API calls
- Zhipu GLM API (`glm-4-flash` model, OpenAI-compatible format)
- JSON parsing with handling for Markdown-wrapped LLM responses
- Word-boundary skill matching with alias table (so "C" matches "C/C++ programming" but not "CSS")
- Loop and sort for batch job comparison

## How to run

```bash
python web_app.py
```

Then open `http://localhost:8010` in your browser, paste your Zhipu API key, one or more job descriptions, and your skills, then click "Rank jobs".

## Notes

- Your API key is never stored — it is only used for the requests.
- This is a learning project built as part of a university internship application.

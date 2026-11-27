# AI Job-Skill Gap Analyzer

A web tool that extracts required skills from a job description using an LLM API, compares them with your own skills, and shows a match score plus what to learn first.

## What it does

- Paste a job description and your own skills into the web page
- The app sends the job description to the Zhipu GLM API with a prompt
- The AI returns the required skills as structured JSON
- The tool compares them with your skills and shows:
  - A **match score** (percentage of required skills you have)
  - Skills you **already have** (green)
  - Skills you **need to learn** (orange)
  - A **priority list** of the top 3 skills to learn first

## Tech stack

- Python 3 (standard library only — no extra packages needed)
- `http.server` for the web interface
- `urllib` for REST API calls
- Zhipu GLM API (`glm-4-flash` model, OpenAI-compatible format)
- JSON parsing with handling for Markdown-wrapped LLM responses
- Exact skill matching with an alias table (avoids short-name false positives, e.g. "C" matching "CSS")

## How to run

```bash
python web_app.py
```

Then open `http://localhost:8000` in your browser, paste your Zhipu API key, a job description, and your skills, then click "Analyze gap".

## Notes

- Your API key is never stored — it is only used for the request.
- This is a learning project built as part of a university internship application.

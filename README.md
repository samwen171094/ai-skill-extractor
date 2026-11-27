# AI Job-Skill Extractor

A simple web tool that extracts required skills from a job description using an LLM API.

## What it does

- Paste a job description into the web page
- The app sends it to the Zhipu GLM API with a prompt
- The AI returns the required skills as structured JSON
- Skills are displayed as clean tags in the browser

## Tech stack

- Python 3 (standard library only — no extra packages needed)
- `http.server` for the web interface
- `urllib` for REST API calls
- Zhipu GLM API (`glm-4-flash` model, OpenAI-compatible format)
- JSON parsing with handling for Markdown-wrapped LLM responses

## How to run

```bash
python web_app.py
```

Then open `http://localhost:8000` in your browser, paste your Zhipu API key and a job description, and click "Extract skills".

## Notes

- Your API key is never stored — it is only used for the request.
- This is a learning project built as part of a university internship application.

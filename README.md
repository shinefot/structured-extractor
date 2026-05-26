# Structured Data Extractor

Extract clean, structured data from any messy text using Claude API. Supports job postings, CVs, emails and news articles.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Claude API](https://img.shields.io/badge/Claude-Haiku-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-1.57-red)

## What it does

Paste any unstructured text and get back clean, machine-readable JSON with typed fields — names, numbers, booleans, and lists properly typed and ready to pipe into a database or another application.

## Two implementations included

### app.py — Structured output prompting
Prompts Claude to return JSON matching a defined schema. Claude follows the instruction and returns well-formatted JSON.

### app2b.py — True function calling (recommended)
Uses Claude's tool use API with formally defined input schemas. Claude calls a typed function with guaranteed field types — salary is always an integer, remote is always a boolean, skills is always a list. The API enforces this — Claude cannot return anything else.

## AI concepts demonstrated

- **Structured output prompting** — instructing an LLM to return data in a specific format
- **Function calling / tool use** — Claude's tool use API with typed input schemas
- **Schema enforcement** — guaranteed field types at the API level, not just prompt-level instructions
- **Multi-type extraction** — four different schemas (job postings, CVs, emails, news articles) with different field types

## The key difference

```python
# Structured prompting — returns text that looks like JSON
prompt = "Return ONLY a valid JSON object with these fields..."
response.content[0].text  # still a string

# True function calling — returns actual typed Python objects
tools = [{"name": "extract_job", "input_schema": {"salary": {"type": "integer"}}}]
response.content[0].input  # {"salary": 80000} — actual integer, not "£80,000"
```

## Tech stack

- Python 3.12
- Anthropic Claude API (claude-haiku) with tool use
- Streamlit for the web interface

## Setup

```bash
git clone https://github.com/shinefot/structured-extractor
cd structured-extractor
python -m venv venv
venv\Scripts\activate
pip install anthropic streamlit
setx ANTHROPIC_API_KEY "your-key-here"
```

## Usage

Run the structured prompting version:
```bash
streamlit run app.py
```

Run the true function calling version:
```bash
streamlit run app2b.py
```

1. Select the document type from the dropdown
2. Click "Load sample text" or paste your own
3. Click Extract
4. See structured JSON output with guaranteed field types
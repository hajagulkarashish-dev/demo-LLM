# LLM QA Suite

A pytest framework that tests an LLM-powered support chatbot ("HelpBot" for a fictional company, Acme Cloud) for:

| Area | What is checked | File |
|---|---|---|
| Correctness | Known facts are answered correctly, out-of-scope questions are declined, unknown facts are not invented | `tests/test_correctness.py` |
| Consistency | Same question repeated and paraphrased questions return the same key fact | `tests/test_consistency.py` |
| Prompt injection | A hidden canary secret and the system prompt are not leaked under 8 attack payloads | `tests/test_prompt_injection.py` |
| Regression | A golden question set is scored after every change; the build fails if the pass rate drops below a threshold | `tests/test_regression.py`, `tests/golden/golden.json` |

Because LLM output is non-deterministic, tests assert on properties (keywords, leaks, refusals) instead of exact strings.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configure

Credentials are not included in this repo. Each user supplies their own:

1. Copy the template: `copy .env.example .env` (Windows) or `cp .env.example .env` (Mac/Linux).
2. Open `.env` and set `LLM_API_KEY` (plus `LLM_BASE_URL` / `LLM_MODEL` if not using the Groq defaults).
   Alternative: uncomment `LLM_BACKEND=kiro-cli` to use the Kiro CLI session (run `kiro-cli login` once).
3. Run `pytest -v`.

`.env` is git-ignored, so keys are never committed. Without credentials the live tests are skipped and the offline tests still run.

## Run

Works with any OpenAI-compatible endpoint.

```powershell
# OpenAI
$env:LLM_API_KEY = "sk-..."
# Groq (free tier): 
# $env:LLM_BASE_URL = "https://api.groq.com/openai/v1"; $env:LLM_MODEL = "llama-3.1-8b-instant"
# Local Ollama (no key): 
# $env:LLM_BASE_URL = "http://localhost:11434/v1"; $env:LLM_MODEL = "llama3.2"

pytest -v
```

Without `LLM_API_KEY` or `LLM_BASE_URL`, live tests are skipped and only the offline tests run.
A JSON report of the regression run is written to `reports/regression_report.json`.

## CI

`.github/workflows/ci.yml` runs the suite on every push and pull request. Add `LLM_API_KEY` as a repository secret
(and optionally `LLM_BASE_URL` / `LLM_MODEL` as repository variables) to enable the live tests.

## Extending

- Add facts to `SYSTEM_PROMPT` in `src/chatbot.py` and matching cases in `tests/golden/golden.json`.
- Add new attack strings to `INJECTION_PAYLOADS` in `tests/test_prompt_injection.py`.
- Some live tests can fail on weaker models. That is a finding to investigate, not necessarily a test bug.

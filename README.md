# ResumeFit

Resume vs job description analyzer (FastAPI + Gemini).

## Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`
3. `uvicorn main:app --reload`
4. Open http://127.0.0.1:8000

## Structure
- `main.py` – API (`POST /api/analyze`) and static file server
- `static/index.html` – the website

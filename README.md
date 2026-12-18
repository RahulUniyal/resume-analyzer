# ResumeFit

An AI-powered web app that compares a resume with a job description and tells you how well they match, what skills are missing, and what to improve.

Upload your resume as a PDF, add the job description as a PDF or plain text, and get a match score with a clear breakdown in about 10–20 seconds.

**Live demo:** https://resume-analyzer-k9oe.onrender.com/

<!-- Add a screenshot: save it as screenshot.png in the repo and uncomment the line below -->
<!-- ![ResumeFit screenshot](screenshot.png) -->

## Features

- Upload the resume and the job description as PDFs (drag and drop or click)
- Or paste the job description as text
- Match score from 0 to 100 with a "Strong / Partial / Weak match" verdict
- Matching skills and missing skills shown separately
- Strengths, weaknesses, and concrete suggestions to improve
- Interview topics to prepare for the role
- Save the report as a PDF from the browser
- Validation for invalid, empty, or oversized files (10 MB limit per file)

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| AI | Google Gemini API (`google-genai`) with structured JSON output |
| Validation | Pydantic |
| Frontend | HTML, CSS, vanilla JavaScript (no build step) |
| Hosting | Render |

## How it works

1. The browser sends the resume PDF and the job description (PDF or text) to `POST /api/analyze`.
2. The backend checks the files and sends them directly to Gemini. No separate text extraction is needed.
3. Gemini returns a JSON report that follows a Pydantic schema (score, skills, strengths, gaps, suggestions, interview topics).
4. The backend validates the JSON and returns it, and the page renders the report.

The API key stays on the server and is never exposed to the browser.

## Project structure

```
resume-analyzer/
├── main.py            # FastAPI app and /api/analyze endpoint
├── requirements.txt   # Python dependencies
├── .env.example       # Example environment file
├── .gitignore
├── README.md
└── static/
    └── index.html     # The website (HTML, CSS, JS)
```

## Run locally

**Requirements:** Python 3.10 or newer and a free [Gemini API key](https://aistudio.google.com/apikey).

1. Clone the repository

   ```bash
   git clone https://github.com/RahulUniyal/resume-analyzer.git
   cd resume-analyzer
   ```

2. Install the dependencies

   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root

   ```
   GEMINI_API_KEY=your_api_key_here
   ```

4. Start the server

   ```bash
   python -m uvicorn main:app --reload
   ```

5. Open http://127.0.0.1:8000 in your browser.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Your Google Gemini API key |
| `GEMINI_MODEL` | No | Model name. Defaults to `gemini-3.5-flash-lite` |

## API

### `POST /api/analyze`

Content type: `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| `resume` | file (PDF) | The candidate's resume. Required |
| `jd_file` | file (PDF) | The job description as a PDF |
| `jd_text` | string | The job description as text, used if `jd_file` is not sent |

Example response:

```json
{
  "candidate_name": "Rahul Uniyal",
  "job_role": "Python Developer",
  "match_score": 72,
  "matching_skills": ["Python", "SQL", "Machine Learning"],
  "missing_skills": ["FastAPI", "REST APIs", "DSA"],
  "strengths": ["..."],
  "weaknesses": ["..."],
  "suggestions": ["..."],
  "interview_topics": ["..."]
}
```

## Deploy on Render

1. Push this repository to GitHub.
2. On [Render](https://render.com), create a new **Web Service** and connect the repository.
3. Use these settings:

   | Setting | Value |
   |---|---|
   | Language | Python 3 |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

4. Add the environment variable `GEMINI_API_KEY` with your key.
5. Click **Create Web Service**.

On Render's free plan the service sleeps after about 15 minutes without traffic, so the first request after a break can take 30–60 seconds.

## Limitations

- Only PDF files are supported for upload, with a 10 MB limit per file.
- The score is an AI estimate and should be used as guidance, not as a hiring decision.
- Scanned (image-only) PDFs may give less accurate results.
- The free Gemini API has rate limits, so many requests in a short time may fail.

## Author

Built by [Rahul Uniyal](https://github.com/RahulUniyal).

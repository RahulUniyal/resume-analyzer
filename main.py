import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found. Add it to your .env file.")

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_BYTES = 10 * 1024 * 1024  # 10 MB per file
BASE_DIR = Path(__file__).parent

client = genai.Client(api_key=API_KEY)
app = FastAPI(title="ResumeFit")


class ResumeMatch(BaseModel):
    candidate_name: str
    job_role: str
    match_score: int = Field(ge=0, le=100)
    matching_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    interview_topics: list[str]


SYSTEM_PROMPT = """
You are an expert AI Resume Analyzer.

You receive a candidate's RESUME and a JOB DESCRIPTION (as PDF or text).
Compare them and analyze: skills, required job skills, relevant experience,
projects and education.

Rules:
- Do not invent candidate information.
- Do not assume missing information.
- Base your analysis only on the provided resume.
- Give a reasonable match score between 0 and 100.
- Be specific about gaps: list missing skills and weaknesses clearly,
  and give concrete, actionable suggestions to close them.
- Keep each list item short (one line).
"""


async def read_pdf(file: UploadFile, label: str) -> types.Part:
    data = await file.read()
    if not data:
        raise HTTPException(400, f"{label} file is empty.")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, f"{label} is larger than 10 MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, f"{label} is not a valid PDF.")
    return types.Part.from_bytes(data=data, mime_type="application/pdf")


@app.post("/api/analyze")
async def analyze(
    resume: UploadFile = File(...),
    jd_file: UploadFile | None = File(None),
    jd_text: str = Form(""),
):
    resume_part = await read_pdf(resume, "Resume")

    jd_text = jd_text.strip()
    if jd_file is not None and jd_file.filename:
        jd_part = await read_pdf(jd_file, "Job description")
        jd_content = ["JOB DESCRIPTION (PDF):", jd_part]
    elif jd_text:
        jd_content = [f"JOB DESCRIPTION:\n{jd_text[:20000]}"]
    else:
        raise HTTPException(400, "Add a job description as a PDF or as text.")

    contents = [
        "RESUME (PDF):",
        resume_part,
        *jd_content,
        "Analyze this resume against the job description and "
        "return the detailed matching report.",
    ]

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=ResumeMatch,
                temperature=0,
            ),
        )
        result = ResumeMatch.model_validate_json(response.text)
    except Exception as e:
        raise HTTPException(502, f"The analysis failed: {e}")

    return result.model_dump()


app.mount("/", StaticFiles(directory=BASE_DIR / "static", html=True), name="static")

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.rag_engine import process_pdf, ask_question

router = APIRouter(prefix="/api")

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


class QuestionRequest(BaseModel):
    session_id: str
    question: str


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File must be under 20 MB.")

    try:
        session_id, chunk_count = process_pdf(contents)
        return {
            "session_id": session_id,
            "filename": file.filename,
            "chunks_indexed": chunk_count,
            "message": f"Indexed {chunk_count} text segments — ready to answer questions.",
        }
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {e}")


@router.post("/ask")
async def ask(req: QuestionRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        return ask_question(req.session_id, req.question)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        detail = _friendly_error(e)
        raise HTTPException(status_code=500, detail=detail)


def _friendly_error(exc: Exception) -> str:
    """Convert raw API exceptions into short, user-readable messages."""
    msg = str(exc)
    if "429" in msg or "quota" in msg.lower() or "rate" in msg.lower():
        return (
            "Groq API rate limit reached. Wait a few seconds and try again, "
            "or check your usage at https://console.groq.com"
        )
    if "401" in msg or "403" in msg or "API_KEY" in msg or "api key" in msg.lower():
        return "Invalid or missing GROQ_API_KEY. Check your .env file."
    if "500" in msg or "internal" in msg.lower():
        return "The AI service returned an internal error. Please try again in a moment."
    if "deadline" in msg.lower() or "timeout" in msg.lower():
        return "The request timed out. Please try again."
    # generic fallback — first sentence only, no stack trace
    first_line = msg.split("\n")[0][:160]
    return f"AI error: {first_line}"

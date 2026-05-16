from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.database import create_tables, get_db, Translation
from app.services.translator import translate_text, detect_language
from dotenv import load_dotenv
import os

load_dotenv()
create_tables()

app = FastAPI(
    title="Pashto Dari English Translator",
    description="AI-powered translator for Pashto, Dari and English",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranslateRequest(BaseModel):
    text: str
    source_language: str = "auto"
    target_language: str = "english"

class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str

@app.get("/")
def root():
    return {"status": "Pashto Dari English Translator is running!"}

@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}

@app.post("/translate", response_model=TranslateResponse)
def translate(request: TranslateRequest, db: Session = Depends(get_db)):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    source_lang = request.source_language
    if source_lang == "auto":
        source_lang = detect_language(request.text)

    if source_lang == request.target_language:
        raise HTTPException(status_code=400, detail="Source and target languages are the same")

    translated = translate_text(request.text, source_lang, request.target_language)

    db_translation = Translation(
        source_text=request.text,
        translated_text=translated,
        source_language=source_lang,
        target_language=request.target_language
    )
    db.add(db_translation)
    db.commit()

    return TranslateResponse(
        original_text=request.text,
        translated_text=translated,
        source_language=source_lang,
        target_language=request.target_language
    )

@app.get("/history")
def get_history(db: Session = Depends(get_db), limit: int = 20):
    translations = db.query(Translation).order_by(
        Translation.created_at.desc()
    ).limit(limit).all()
    return {"history": [
        {
            "id": t.id,
            "source_text": t.source_text,
            "translated_text": t.translated_text,
            "source_language": t.source_language,
            "target_language": t.target_language,
            "created_at": t.created_at
        }
        for t in translations
    ]}

@app.delete("/history/{translation_id}")
def delete_translation(translation_id: int, db: Session = Depends(get_db)):
    translation = db.query(Translation).filter(Translation.id == translation_id).first()
    if not translation:
        raise HTTPException(status_code=404, detail="Translation not found")
    db.delete(translation)
    db.commit()
    return {"message": "Deleted successfully"}
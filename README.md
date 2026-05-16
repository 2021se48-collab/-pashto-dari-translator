# Pashto Dari English AI Translator

AI-powered REST API for translating between Pashto, Dari, and English.

Built with FastAPI + Groq LLM API + SQLAlchemy.

## Live Demo
https://pashto-dari-eng-translator.onrender.com/docs

## Features
- Auto language detection
- Pashto, Dari, English translation
- Translation history storage
- REST API with Swagger UI

## Tech Stack
- FastAPI
- Groq LLM API (LLaMA)
- SQLite + SQLAlchemy
- Python 3
- Render (deployment)

## API Endpoints
- POST /translate
- GET /history
- DELETE /history/{id}
- GET /health

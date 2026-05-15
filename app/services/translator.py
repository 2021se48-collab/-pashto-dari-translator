import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

LANGUAGE_NAMES = {
    "pashto": "Pashto (پښتو)",
    "dari": "Dari (دری)",
    "english": "English"
}

def detect_language(text: str) -> str:
    prompt = f"""Detect the language of this text and reply with ONLY one word:
- Reply 'pashto' if it is Pashto
- Reply 'dari' if it is Dari/Farsi
- Reply 'english' if it is English

Text: {text}

Reply with only one word (pashto, dari, or english):"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=10,
        temperature=0
    )
    detected = response.choices[0].message.content.strip().lower()
    if "pashto" in detected:
        return "pashto"
    elif "dari" in detected or "farsi" in detected or "persian" in detected:
        return "dari"
    else:
        return "english"

def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    source_name = LANGUAGE_NAMES.get(source_lang, source_lang)
    target_name = LANGUAGE_NAMES.get(target_lang, target_lang)

    # Normalize text — convert ALL CAPS to normal case for better translation
    normalized_text = normalize_text(text)

    prompt = f"""You are an expert translator specializing in Pashto, Dari, and English.

Translate the following text from {source_name} to {target_name}.

CRITICAL RULES:
- Translate EVERY word — including words written in capital letters
- Do NOT keep any English words if translating to Pashto or Dari
- Translate the MEANING not just the words
- Use proper Arabic script for Pashto and Dari
- Provide ONLY the translation, no explanations
- Translate casual/informal language naturally

Text to translate:
{normalized_text}

{target_name} Translation:"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000,
        temperature=0.1
    )
    return response.choices[0].message.content.strip()

def normalize_text(text: str) -> str:
    words = text.split()
    normalized = []
    for word in words:
        # If word is ALL CAPS and longer than 2 chars, convert to title case
        if word.isupper() and len(word) > 2 and word.isalpha():
            normalized.append(word.capitalize())
        else:
            normalized.append(word)
    return ' '.join(normalized)
import os
import textract
import PyPDF2
import docx
import spacy
from .skills_list import SKILLS

def extract_text_from_resume(file_path):
    text = ""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
        except:
            text = textract.process(file_path).decode("utf-8")

    elif ext == ".docx":
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"

    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

    else:
        # fallback for other formats
        text = textract.process(file_path).decode("utf-8")

    return text.strip()


nlp = spacy.load("en_core_web_sm")

def extract_skills_from_text(text):
    extracted = []
    doc = nlp(text)

    # Keyword-based check
    for token in doc:
        for skill in SKILLS:
            if skill.lower() in token.text.lower():
                extracted.append(skill)

    # Remove duplicates
    return list(set(extracted))
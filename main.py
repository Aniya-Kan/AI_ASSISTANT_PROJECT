from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from docx import Document
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

database = []

def load_documents():
    global database
    files = [f for f in os.listdir() if f.endswith(".docx")]

    for file in files:
        try:
            doc = Document(file)
        except:
            continue

        full_text = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        current_article = None
        article_buffer = []

        for line in full_text:
            if line.startswith("Статья"):
                if current_article and article_buffer:
                    database.append({
                        "law": file,
                        "article": current_article,
                        "text": " ".join(article_buffer)
                    })
                    article_buffer = []
                current_article = line
            elif current_article:
                article_buffer.append(line)

        if current_article and article_buffer:
            database.append({
                "law": file,
                "article": current_article,
                "text": " ".join(article_buffer)
            })

    print(f"📚 Загружено статей: {len(database)}")

load_documents()

class Question(BaseModel):
    question: str

def find_answer(question):
    question_words = question.lower().split()
    scored_results = []

    for item in database:
        text = item["text"].lower()
        score = sum(word in text for word in question_words)
        if score > 0:
            scored_results.append((score, item))

    if not scored_results:
        return {"answer": "Ничего не найдено"}

    scored_results.sort(reverse=True, key=lambda x: x[0])
    top_results = scored_results[:3]

    results = []
    for score, r in top_results:
        results.append({
            "law": r["law"],
            "article": r["article"],
            "score": score,
            "text": r["text"][:500]
        })

    return {"results": results}

@app.post("/ask")
def ask(q: Question):
    return find_answer(q.question)
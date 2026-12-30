import json
import os
from typing import List, Optional

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

load_dotenv()
Base.metadata.create_all(bind=engine)
app = FastAPI(title="Media Tracker API")

FALLBACK_CATALOG = [
    {"title": "Aylak Adam", "media_type": "book", "genre": "Psikolojik Roman", "reason": "Karakter derinliği ve yabancılaşma temasına çok yakın."},
    {"title": "Tutunamayanlar", "media_type": "book", "genre": "Psikolojik Roman", "reason": "Bireyin iç dünyası ve sorgulamaları üzerine güçlü bir klasik."},
    {"title": "Interstellar", "media_type": "movie", "genre": "Bilim Kurgu", "reason": "Zaman kurgusu ve atmosfer açısından Inception severlerin favorisi."},
    {"title": "Dark", "media_type": "series", "genre": "Bilim Kurgu", "reason": "Katmanlı zaman kurgusu ve gizem yapısıyla öne çıkıyor."},
    {"title": "Severance", "media_type": "series", "genre": "Psikolojik Gerilim", "reason": "Psikolojik derinlik ve güçlü atmosfer arayanlar için birebir."},
]


@app.get("/")
def read_root():
    return {"message": "Media Tracker API çalışıyor!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/items", response_model=schemas.MediaItemResponse, status_code=201)
def create_item(item: schemas.MediaItemCreate, db: Session = Depends(get_db)):
    db_item = models.MediaItem(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@app.get("/items", response_model=List[schemas.MediaItemResponse])
def get_items(media_type: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.MediaItem)
    return query.filter(models.MediaItem.media_type == media_type).all() if media_type else query.all()


@app.get("/items/{item_id}", response_model=schemas.MediaItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    return item


@app.put("/items/{item_id}", response_model=schemas.MediaItemResponse)
def update_item(item_id: int, item_update: schemas.MediaItemCreate, db: Session = Depends(get_db)):
    item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    for key, value in item_update.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    db.delete(item)
    db.commit()
    return {"message": "İçerik silindi"}


@app.post("/recommendations")
def get_recommendations(target_type: Optional[str] = None, db: Session = Depends(get_db)):
    favorites = db.query(models.MediaItem).filter(models.MediaItem.rating >= 8).order_by(models.MediaItem.rating.desc()).all()
    if not favorites:
        return {"based_on": [], "source": "none", "recommendations": []}

    fav_titles = [f"{i.title} ({i.genre or 'Genel'}, {i.rating}/10)" for i in favorites]
    api_key = os.getenv("GEMINI_API_KEY")

    if api_key:
        rule = f"Sadece '{target_type}' türünde öneri ver." if target_type else "Kitap (book), film (movie) veya dizi (series) karışık öneri ver."
        prompt = (
            f"Sevilen içerikler: {', '.join(fav_titles)}. 3 yeni öneri üret. {rule} "
            'SADECE JSON dizisi döndür: [{"title":"...","media_type":"book|movie|series","genre":"...","reason":"..."}]'
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"

        payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
        try:
            res = httpx.post(url, json=payload, timeout=30.0)
            res.raise_for_status()
            text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
            return {"based_on": fav_titles, "source": "gemini", "recommendations": json.loads(text)}
        except Exception as e:
            print("GEMINI HATASI:", repr(e))

    recs = [r for r in FALLBACK_CATALOG if not target_type or r["media_type"] == target_type]
    return {"based_on": fav_titles, "source": "fallback", "recommendations": recs[:3]}

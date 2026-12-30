from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas

# Uygulama başlarken tabloları PostgreSQL'de oluştur
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Media Tracker & AI Recommendation API",
    description="Kitap, film ve dizi takip ve yapay zekâ destekli öneri servisi.",
    version="0.2.0",
)

@app.get("/")
def root():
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
def list_items(
    media_type: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.MediaItem)
    if media_type:
        query = query.filter(models.MediaItem.media_type == media_type)
    if status:
        query = query.filter(models.MediaItem.status == status)
    return query.order_by(models.MediaItem.created_at.desc()).all()

@app.get("/items/{item_id}", response_model=schemas.MediaItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    return db_item

@app.put("/items/{item_id}", response_model=schemas.MediaItemResponse)
def update_item(item_id: int, item: schemas.MediaItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    update_data = item.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.MediaItem).filter(models.MediaItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı")
    db.delete(db_item)
    db.commit()
    return None

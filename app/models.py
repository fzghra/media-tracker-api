from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


class MediaItem(Base):
	__tablename__ = "media_items"

	id = Column(Integer, primary_key=True, index=True)
	title = Column(String(200), nullable=False)
	media_type = Column(String(20), nullable=False)  # "book", "movie", "series"
	creator = Column(String(150), nullable=True)  # Yazar veya Yönetmen
	genre = Column(String(100), nullable=True)  # Tür
	status = Column(String(30), default="planned")  # "planned", "in_progress", "completed"
	rating = Column(Float, nullable=True)  # 1 - 10 arası puan
	notes = Column(Text, nullable=True)  # Kişisel notlar / yorum
	created_at = Column(DateTime(timezone=True), server_default=func.now())

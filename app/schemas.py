from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MediaItemBase(BaseModel):
	title: str = Field(..., min_length=1, max_length=200)
	media_type: str = Field(..., description="book, movie veya series")
	creator: Optional[str] = None
	genre: Optional[str] = None
	status: str = "planned"  # planned, in_progress, completed
	rating: Optional[float] = Field(None, ge=1, le=10)
	notes: Optional[str] = None


class MediaItemCreate(MediaItemBase):
	pass


class MediaItemUpdate(BaseModel):
	title: Optional[str] = None
	media_type: Optional[str] = None
	creator: Optional[str] = None
	genre: Optional[str] = None
	status: Optional[str] = None
	rating: Optional[float] = Field(None, ge=1, le=10)
	notes: Optional[str] = None


class MediaItemResponse(MediaItemBase):
	id: int
	created_at: datetime

	model_config = {"from_attributes": True}

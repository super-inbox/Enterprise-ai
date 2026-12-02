from sqlmodel import SQLModel, Field
from typing import Optional

class Subtitle(SQLModel, table=True):
    __tablename__="Subtitles"
    Id: Optional[int] = Field(default=None, primary_key=True)
    VideoId: str = Field(index=True)
    SegmentIndex: int
    StartTime: float
    EndTime: float
    Text: str
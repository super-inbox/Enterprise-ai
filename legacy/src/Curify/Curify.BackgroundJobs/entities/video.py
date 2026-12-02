from datetime import datetime, timezone
from typing import Optional
import uuid
from sqlmodel import Column, DateTime, SQLModel, Field, func

class Video(SQLModel, table=True):
    __tablename__="Videos"
    Id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    VideoName: str = Field(index=True)
    Description: Optional[str] = None
    FilePath: str
    CreatedAt: Optional[datetime] = Field(
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(timezone.utc), nullable=True
        )
    )
    UpdatedAt: Optional[datetime] = Field(
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(timezone.utc), nullable=True
        )
    )
    IsDeleted: bool = Field(default=False)
    FamilyId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    UserId: str
    Status: Optional[int] = None
    Language: Optional[str] = None
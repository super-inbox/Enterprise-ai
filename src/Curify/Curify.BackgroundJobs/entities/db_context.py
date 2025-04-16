from typing import Any
from sqlmodel import Session, select
from entities.database import get_session
from entities.video import Video
from entities.subtitle import Subtitle
from datetime import datetime, timezone

# videos
def query_video(id: str, session: Session):
    statement = select(Video).where(Video.Id == id)
    video = session.exec(statement).one()
    return video

def update_video(id: str, file_path: str, session: Session):
    statement = select(Video).where(Video.Id == id)
    video = session.exec(statement).one()
    video.UpdatedAt = datetime.now(timezone.utc)
    video.FilePath = file_path
    video.Status = 1
    session.add(video)
    return video

#subtitles
def query_subtitles(session: Session):
    statement = select(Subtitle)
    subtitles = session.exec(statement).all()
    session.close()
    return subtitles

def insert_subtitles(subtitles, session: Session):
    for subtitle in subtitles:
        session.add(subtitle)

def update_subtitles(source_id, update_subtitles, session: Session):
    statement = select(Subtitle).where(Subtitle.VideoId == source_id)
    subtitles = session.exec(statement).all()
    if len(subtitles) == 0:
        insert_subtitles(update_subtitles, session)
    else:
        for (update_subtitle, subtitle) in zip(update_subtitles, subtitles):
            subtitle.Text = update_subtitle.Text
            session.add(subtitle)

def split_subtitles(source_id, target_id, subtitles):
    source, target = [], []
    for i, s in enumerate(subtitles):
        source.append(Subtitle(
            VideoId=source_id,
            SegmentIndex=i,
            StartTime=s["start"],
            EndTime=s["end"],
            Text=s["original"]
        ))

        target.append(Subtitle(
            VideoId=target_id,
            SegmentIndex=i,
            StartTime=s["start"],
            EndTime=s["end"],
            Text=s["translated"]
        ))
        
    return source, target        
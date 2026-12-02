from typing import Annotated

from fastapi import Depends, HTTPException
from sqlmodel import create_engine, Session
from models.user import *
from models.task import *

sqlite_file_name = "curify_ideas.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# remove echo when using in production
engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine, checkfirst=True)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

# =============================================
# Section: User
# =============================================
def create_user(user: UserCreate, session: SessionDep) -> User:
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

def get_user(user_id: int, session: SessionDep):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Hero not found")
    return user

# =============================================
# Section: Task
# =============================================
def create_task(task: Task, session: SessionDep) -> Task:
    db_task = Task.model_validate(task)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

def get_task_by_user_id(user_id: int, session: SessionDep):
    task = session.get(Task, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Hero not found")
    return task

def update_task(user_id: int, task: TaskUpdate, session: SessionDep):
    db_task = session.get(User, user_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Hero not found")
    task_data = task.model_dump(exclude_unset=True)
    db_task.sqlmodel_update(task_data)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

# def execute_with_retry(sql, params=(), attempts=5, delay=1, db_name = 'curify_ideas.db'):
#     for attempt in range(attempts):
#         try:
#             with sqlite3.connect(db_name) as conn:
#                 cursor = conn.cursor()
#                 cursor.execute(sql, params)
#                 conn.commit()
#                 break
#         except sqlite3.OperationalError as e:
#             if "database is locked" in str(e) and attempt < attempts - 1:
#                 time.sleep(delay)
#             else:
#                 raise e

# def enable_wal_mode(db_name = 'curify_ideas.db'):
#     with sqlite3.connect(db_name) as conn:
#         cursor = conn.cursor()
#         cursor.execute("PRAGMA journal_mode=WAL;")
#         conn.commit()

# # Create SQLite DB and table
# def create_db(db_name = 'curify_ideas.db'):
#     with sqlite3.connect(db_name, timeout=30) as conn:
#         c = conn.cursor()
#         c.execute('''CREATE TABLE IF NOT EXISTS sessions (
#             session_id TEXT,
#             ip_address TEXT,
#             project_desc TEXT,
#             idea_desc TEXT,
#             idea_analysis TEXT,
#             prioritization_steps TEXT,
#             timestamp DATETIME,
#             PRIMARY KEY (session_id, timestamp)
#             )
#         ''')
#         conn.commit()

# # Function to insert session data into the SQLite database
# def insert_session_data(session_id, ip_address, project_desc, idea_desc, idea_analysis, prioritization_steps, db_name = 'curify_ideas.db'):
#     execute_with_retry('''
#         INSERT INTO sessions (session_id, ip_address, project_desc, idea_desc, idea_analysis, prioritization_steps, timestamp)
#         VALUES (?, ?, ?, ?, ?, ?, ?)
#     ''', (session_id, ip_address, project_desc, idea_desc, json.dumps(idea_analysis), json.dumps(prioritization_steps), datetime.now()), db_name)
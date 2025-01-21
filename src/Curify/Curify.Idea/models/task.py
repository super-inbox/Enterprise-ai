from typing import Union

from sqlmodel import SQLModel, Field

class TaskBase(SQLModel):
    task_id: Union[int, None] = Field(default=None, primary_key=True)
    user_id: Union[int, None] = Field(default=None, foreign_key="users.user_id")

class Task(TaskBase, table=True):
    __tablename__ = 'tasks'
    message: str
    execution_result: Union[str, None] = Field(default=None)
    embedding: str

class TaskCreate(TaskBase):
    message: str

class TaskUpdate(TaskBase):
    message: Union[str, None] = None
    execution_result: Union[int, None] = None
    embedding: Union[str, None] = None
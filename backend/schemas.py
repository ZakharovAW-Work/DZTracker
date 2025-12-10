# backend/schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProjectCreate(BaseModel):
    title: str

class ProjectOut(BaseModel):
    id: int
    title: str

    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    title: str
    project_id: int
    parent_task_id: Optional[int] = None

class TaskOut(BaseModel):
    id: int
    title: str
    project_id: int
    parent_task_id: Optional[int]

    class Config:
        from_attributes = True
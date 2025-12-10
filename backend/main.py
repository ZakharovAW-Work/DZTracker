import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .models import Base

# Импорты из вашего проекта
from .database import get_db, engine
from .models import Base, Project, Task
from .schemas import ProjectCreate, ProjectOut, TaskCreate, TaskOut
# Укажите путь к папке с фронтендом


FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app = FastAPI()

# Раздаём статические файлы (CSS, JS)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.on_event("startup")
async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/home", response_class=HTMLResponse)
async def home():
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        return HTMLResponse("<h2>index.html не найден!</h2>", status_code=404)
    return index_path.read_text(encoding="utf-8")


# --- Projects ---
@app.post("/api/projects", response_model=ProjectOut)
async def create_project(project: ProjectCreate, db: AsyncSession = Depends(get_db)):
    db_project = Project(title=project.title)
    db.add(db_project)
    await db.commit()
    await db.refresh(db_project)
    return db_project

@app.get("/api/projects", response_model=list[ProjectOut])
async def get_projects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project))
    return result.scalars().all()

@app.delete("/api/projects/{project_id}", status_code=204)
async def delete_project(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    await db.delete(project)
    await db.commit()
    return


# --- Tasks ---
@app.post("/api/tasks", response_model=TaskOut)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    # Проверка: существует ли проект
    proj = await db.execute(select(Project).where(Project.id == task.project_id))
    if not proj.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")
    # Проверка: если parent_task_id указан — существует ли задача?
    if task.parent_task_id:
        parent = await db.execute(select(Task).where(Task.id == task.parent_task_id))
        if not parent.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Parent task not found")
    
    db_task = Task(
        title=task.title,
        project_id=task.project_id,
        parent_task_id=task.parent_task_id
    )
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

@app.get("/api/projects/{project_id}/tasks", response_model=list[TaskOut])
async def get_tasks_by_project(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.project_id == project_id))
    return result.scalars().all()
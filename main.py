from fastapi import FastAPI, HTTPException, Depends
from schemas import TaskCreate, TaskResponse
from contextlib import asynccontextmanager
from database import init_db, get_db
from sqlalchemy import select
from models import Task

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(lifespan=lifespan)

task_dict: dict[int, dict] = {}
current_id: int = 0

@app.get('/tasks')
async def get_tasks(db = Depends(get_db)):
    result = await db.execute(select(Task))
    tasks = result.scalars().all()
    return tasks

@app.post('/tasks', status_code=201)
async def add_task(task: TaskCreate, db = Depends(get_db)):
    new_task = Task(**task.model_dump())
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return {'tasks': new_task, 'message': 'Task added'}

@app.get('/tasks/{task_id}')
async def get_task(task_id: int, db = Depends(get_db)):
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail='Task not found')
    return task

@app.put('/tasks/{task_id}')
def update_task(task_id: int, task: TaskCreate):
    if task_id not in task_dict:
        raise HTTPException(status_code=404, detail='Task not found')
    task_dict[task_id] = task.model_dump()
    return {'tasks': task.model_dump(), 'message': 'Task updated'}

@app.delete('/tasks/{task_id}')
def delete_task(task_id: int):
    if task_id not in task_dict:
        raise HTTPException(status_code=404, detail='Task not found')
    task_dict.pop(task_id)
    return {'tasks': task_dict, 'message': 'Task deleted'}

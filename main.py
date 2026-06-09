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
async def update_task(task_id: int, task_data: TaskCreate, db = Depends(get_db)):
    existing_task = await db.get(Task, task_id)
    if existing_task is None:
        raise HTTPException(status_code=404, detail='Task not found')
    existing_task.title = task_data.title
    existing_task.description = task_data.description
    existing_task.done = task_data.done
    await db.commit()
    await db.refresh(existing_task)
    return {'tasks': existing_task, 'message': 'Task updated'}

@app.delete('/tasks/{task_id}')
async def delete_task(task_id: int, db = Depends(get_db)):
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail='Task not found')
    await db.delete(task)
    await db.commit()
    return {'tasks': task, 'message': 'Task deleted'}

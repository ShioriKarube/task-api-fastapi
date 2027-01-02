from typing import Annotated
from fastapi import FastAPI, HTTPException, Depends, Query
from schemas import TaskCreate, TaskResponse
from database import get_db
from sqlalchemy import select
from models import Task
from auth import router as auth_router, get_current_user

app = FastAPI()
app.include_router(auth_router)

@app.get('/tasks', response_model=list[TaskResponse])
async def get_tasks(
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    current_user = Depends(get_current_user),
    db = Depends(get_db),
):
    """List the current user's tasks, ordered by id, one page at a time."""
    result = await db.execute(
        select(Task)
        .where(Task.user_id == current_user.id)
        .order_by(Task.id)
        .limit(limit)
        .offset(offset)
    )
    tasks = result.scalars().all()
    return tasks

@app.post('/tasks', status_code=201, response_model=TaskResponse)
async def add_task(task: TaskCreate, current_user = Depends(get_current_user), db = Depends(get_db)):
    """Create a new task owned by the current user."""
    data = task.model_dump()
    data['user_id'] = current_user.id
    new_task = Task(**data)
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task

@app.get('/tasks/{task_id}', response_model=TaskResponse)
async def get_task(task_id: int, current_user = Depends(get_current_user), db = Depends(get_db)):
    """
    Retrieve a single task by id.

    Returns 404 if the task doesn't exist or belongs to another user, so ownership can't be
    inferred from the response.
    """
    task = await db.get(Task, task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail='Task not found')
    return task

@app.put('/tasks/{task_id}', response_model=TaskResponse)
async def update_task(task_id: int, task_data: TaskCreate, current_user = Depends(get_current_user), db = Depends(get_db)):
    """
    Update a task by id.

    Returns 404 if the task doesn't exist or belongs to another user.
    """
    existing_task = await db.get(Task, task_id)
    if existing_task is None or existing_task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail='Task not found')
    existing_task.title = task_data.title
    existing_task.description = task_data.description
    existing_task.done = task_data.done
    existing_task.due_date = task_data.due_date
    await db.commit()
    await db.refresh(existing_task)
    return existing_task

@app.delete('/tasks/{task_id}')
async def delete_task(task_id: int, current_user = Depends(get_current_user), db = Depends(get_db)):
    """
    Delete a task by id.

    Returns 404 if the task doesn't exist or belongs to another user.
    """
    task = await db.get(Task, task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail='Task not found')
    await db.delete(task)
    await db.commit()
    return {'message': 'Task deleted'}

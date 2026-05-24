from fastapi import FastAPI
from schemas import TaskCreate, TaskResponse

app = FastAPI()

task_dict: dict[int, dict] = {}


@app.get("/tasks")
def get_tasks():
    return task_dict
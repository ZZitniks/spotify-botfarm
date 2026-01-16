from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List
from app.models.task import TaskCreate, Task, AccountCreate, Account
from app.services.task_manager import TaskManager

router = APIRouter()
task_manager = TaskManager()

@router.post("/tasks", response_model=dict)
async def create_task(task: TaskCreate):
    """Создание новой задачи"""
    task_id = await task_manager.create_task(task.dict())
    return {"task_id": task_id, "message": "Task created successfully"}

@router.get("/tasks/{task_id}", response_model=dict)
async def get_task(task_id: int):
    """Получение информации о задаче"""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("/tasks", response_model=List[dict])
async def list_tasks(limit: int = 10):
    """Список задач"""
    task_ids = task_manager.get_pending_tasks(limit)
    tasks = []
    for tid in task_ids:
        task = task_manager.get_task(tid)
        if task:
            tasks.append(task)
    return tasks

@router.post("/accounts", response_model=dict)
async def add_account(account: AccountCreate):
    """Добавление нового аккаунта"""
    # Здесь будет логика сохранения в базу данных
    return {"message": "Account added successfully", "account": account.dict()}

@router.get("/accounts", response_model=List[dict])
async def list_accounts(active_only: bool = True):
    """Список аккаунтов"""
    # Здесь будет логика получения из базы данных
    return []

@router.get("/stats", response_model=dict)
async def get_statistics():
    """Получение статистики"""
    return task_manager.get_statistics()

@router.post("/start")
async def start_botfarm():
    """Запуск ботофермы"""
    return {"message": "BotFarm started", "status": "running"}

@router.post("/stop")
async def stop_botfarm():
    """Остановка ботофермы"""
    return {"message": "BotFarm stopped", "status": "stopped"}
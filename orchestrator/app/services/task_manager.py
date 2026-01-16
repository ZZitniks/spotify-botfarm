import redis
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Optional
from app.core.config import settings
from app.models.task import Task, TaskStatus

class TaskManager:
    def __init__(self):
        self.redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.task_queue = "tasks:queue"
        self.results_queue = "tasks:results"
        
    async def create_task(self, task_data: Dict) -> int:
        """Создание новой задачи"""
        task_id = self.redis.incr("task_counter")
        task = {
            "id": task_id,
            "status": TaskStatus.PENDING.value,
            "created_at": datetime.now().isoformat(),
            **task_data
        }
        
        self.redis.hset(f"task:{task_id}", mapping=task)

        self.redis.rpush(self.task_queue, task_id)
        
        return task_id
    
    def get_task(self, task_id: int) -> Optional[Dict]:
        """Получение задачи по ID"""
        task = self.redis.hgetall(f"task:{task_id}")
        return task if task else None
    
    def get_pending_tasks(self, limit: int = 10) -> List[int]:
        """Получение задач из очереди"""
        task_ids = self.redis.lrange(self.task_queue, 0, limit - 1)
        return [int(tid) for tid in task_ids]
    
    def assign_task(self, worker_id: str) -> Optional[Dict]:
        """Назначение задачи воркеру"""
        task_id = self.redis.lpop(self.task_queue)
        if not task_id:
            return None
            
        task = self.get_task(int(task_id))
        if task:
            self.redis.hset(f"task:{task_id}", "status", TaskStatus.RUNNING.value)
            self.redis.hset(f"task:{task_id}", "started_at", datetime.now().isoformat())
            self.redis.hset(f"task:{task_id}", "worker_id", worker_id)
            
        return task
    
    def complete_task(self, task_id: int, results: List[Dict]):
        """Завершение задачи с результатами"""
        self.redis.hset(f"task:{task_id}", "status", TaskStatus.COMPLETED.value)
        self.redis.hset(f"task:{task_id}", "completed_at", datetime.now().isoformat())
        self.redis.hset(f"task:{task_id}", "results", json.dumps(results))
        
        self.redis.rpush(self.results_queue, json.dumps({
            "task_id": task_id,
            "completed_at": datetime.now().isoformat(),
            "results": results
        }))
    
    def fail_task(self, task_id: int, error: str):
        """Помечаем задачу как проваленную"""
        self.redis.hset(f"task:{task_id}", "status", TaskStatus.FAILED.value)
        self.redis.hset(f"task:{task_id}", "error", error)
    
    def get_statistics(self) -> Dict:
        """Получение статистики по задачам"""
        stats = {
            "pending": self.redis.llen(self.task_queue),
            "total": int(self.redis.get("task_counter") or 0),
            "workers": len(self.redis.smembers("active_workers")),
        }
        return stats
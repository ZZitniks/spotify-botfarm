from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskType(str, Enum):
    LISTEN = "listen"
    LIKE = "like"
    FOLLOW = "follow"
    PLAYLIST = "playlist"

class AccountBase(BaseModel):
    email: str
    username: Optional[str] = None
    is_active: bool = True
    proxy_id: Optional[int] = None
    platform: str = "spotify"
    metadata: Optional[Dict] = {}

class AccountCreate(AccountBase):
    password: str

class Account(AccountBase):
    id: int
    created_at: datetime
    last_used: Optional[datetime]
    
    class Config:
        from_attributes = True

class TaskBase(BaseModel):
    track_url: str
    task_type: TaskType = TaskType.LISTEN
    duration_seconds: int = Field(180, ge=30, le=600)
    accounts_count: int = Field(1, ge=1, le=50)
    metadata: Optional[Dict] = {}

class TaskCreate(TaskBase):
    pass

class Task(TaskBase):
    id: int
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    results: Optional[List[Dict]] = []
    
    class Config:
        from_attributes = True

class Proxy(BaseModel):
    id: int
    address: str
    protocol: str
    country: Optional[str]
    is_active: bool
    last_checked: datetime
    success_rate: float
    
    class Config:
        from_attributes = True
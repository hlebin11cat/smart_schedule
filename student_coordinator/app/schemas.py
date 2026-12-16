from pydantic import BaseModel
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional, List

class RegistrationUser(BaseModel):
    """Регистрация нового студента"""
    username: str
    password: str
    group_number: Optional[str] = None
    city: str = "Псков"

class ResponseUser(BaseModel):
    """Что возвращаем студенту после регистрации"""
    id: int
    username: str
    group_number: Optional[str]
    city: str
    class Config:
        from_attributes = True

class CreateTaskLink(BaseModel):
    """Создание ссылки на задачу"""
    url: str
    description: Optional[str] = None

class ResponseTaskLink(BaseModel):
    """Что возвращаем студенту"""
    id: int
    url: str
    description: Optional[str]
    class Config:
        from_attributes = True

class CreateTask(BaseModel):
    """Создание задачи"""
    title: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    lesson_id: Optional[int] = None

class ResponseTask(BaseModel):
    """Что возвращаем студенту"""
    id: int
    title: str
    description: Optional[str]
    deadline: Optional[datetime]
    is_done: bool
    lesson_id: Optional[int]
    links: List[ResponseTaskLink] = []
    class Config:
        from_attributes = True

class LessonCreate(BaseModel):
    """Создание пары"""
    date: Optional[str] = None
    day_of_week: str
    lesson_number: int
    subject: str
    room: Optional[str] = None
    teacher: Optional[str] = None

class LessonResponse(BaseModel):
    """Что возвращаем студенту"""
    id: int
    date: Optional[str]
    day_of_week: str
    lesson_number: int
    subject: str
    room: Optional[str]
    teacher: Optional[str]
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    """Схема для входа в систему"""
    username: str
    password: str

class ResponseToken(BaseModel):
    """Что возвращаем после успешного входа"""
    token: str
    user_id: int

class CreateAdvice(BaseModel):
    text: str
    tags: str
    target_group: str = "all"

class CreateReaction(BaseModel):
    emoji: str

class ResponseReaction(BaseModel):
    id: int
    advice_id: int
    user_id: int
    emoji: str

    model_config = ConfigDict(from_attributes=True)

class ResponseAdvice(BaseModel):
    id: int
    text: str
    tags: Optional[str] = None
    target_group: Optional[str] = "all"
    author_id: int
    reactions: List[ResponseReaction] = []
    model_config = ConfigDict(from_attributes=True)
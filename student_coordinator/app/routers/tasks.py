from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Task, TaskLink
from app.schemas import CreateTask, ResponseTask, CreateTaskLink, ResponseTaskLink
from datetime import datetime, timedelta

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=ResponseTask)
def create_task(user_id: int, task: CreateTask, db: Session = Depends(get_db)):
    """Создать задачу (можно привязать к уроку через lesson_id)."""
    db_task = Task(user_id=user_id, **task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/", response_model=list[ResponseTask])
def get_tasks(user_id: int, db: Session = Depends(get_db)):
    """Получить все задачи пользователя с ссылками."""
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    
    for task in tasks:
        task.links = db.query(TaskLink).filter(TaskLink.task_id == task.id).all()
    
    return tasks

@router.put("/{task_id}/done", response_model=ResponseTask)
def mark_task_done(task_id: int, db: Session = Depends(get_db)):
    """Переключить статус задачи (выполнено - активно)."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    db_task.is_done = not db_task.is_done
    db.commit()
    db.refresh(db_task)
    return db_task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Удалить задачу."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Задача удалена"}

@router.post("/{task_id}/links", response_model=ResponseTaskLink)
def add_link_to_task(task_id: int, link: CreateTaskLink, db: Session = Depends(get_db)):
    """Добавить ссылку к задаче."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    db_link = TaskLink(task_id=task_id, **link.model_dump())
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link

@router.get("/{task_id}/links", response_model=list[ResponseTaskLink])
def get_task_links(task_id: int, db: Session = Depends(get_db)):
    """Получить все ссылки задачи."""
    return db.query(TaskLink).filter(TaskLink.task_id == task_id).all()

@router.put("/{task_id}", response_model=ResponseTask)
def update_task(task_id: int, task: CreateTask, db: Session = Depends(get_db)):
    """Обновить задачу."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    for key, value in task.model_dump().items():
        setattr(db_task, key, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task

@router.delete("/{task_id}/links/{link_id}")
def delete_link_from_task(task_id: int, link_id: int, db: Session = Depends(get_db)):
    """Удалить ссылку из задачи."""
    db_link = db.query(TaskLink).filter(
        TaskLink.id == link_id,
        TaskLink.task_id == task_id
    ).first()
    if not db_link:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    
    db.delete(db_link)
    db.commit()
    return {"message": "Ссылка удалена"}

@router.get("/reminders")
def get_reminders(user_id: int, days_ahead: int = 3, db: Session = Depends(get_db)):
    """Получить невыполненные задачи с дедлайном на ближайшие N дней"""
    today = datetime.now().date()
    future_date = today + timedelta(days=days_ahead)
    
    tasks = db.query(Task).filter(
        Task.user_id == user_id,
        Task.is_done == False,
        Task.deadline >= today,
        Task.deadline <= future_date
    ).all()
    
    return tasks

@router.get("/search")
def search_tasks(user_id: int, query: str, db: Session = Depends(get_db)):
    all_tasks = db.query(Task).filter(Task.user_id == user_id).all()
    found_tasks = []
    
    for task in all_tasks:
        if query.lower() in task.title.lower():
            task.links = db.query(TaskLink).filter(TaskLink.task_id == task.id).all()
            found_tasks.append(task)
            
    return found_tasks
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Lesson
from app.schemas import LessonCreate, LessonResponse

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.post("/", response_model=LessonResponse)
def create_lesson(user_id: int, lesson: LessonCreate, db: Session = Depends(get_db)):
    """Создать новый урок для пользователя."""
    db_lesson = Lesson(user_id=user_id, **lesson.model_dump())
    db.add(db_lesson)
    db.commit()
    db.refresh(db_lesson)
    return db_lesson


@router.get("/", response_model=list[LessonResponse])
def get_lessons(user_id: int, db: Session = Depends(get_db)):
    """Получить все уроки пользователя."""
    return db.query(Lesson).filter(Lesson.user_id == user_id).all()


@router.get("/{lesson_id}", response_model=LessonResponse)
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    """Получить конкретный урок по ID."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    return lesson


@router.put("/{lesson_id}", response_model=LessonResponse)
def update_lesson(lesson_id: int, lesson: LessonCreate, db: Session = Depends(get_db)):
    """Обновить урок."""
    db_lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not db_lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    
    for key, value in lesson.model_dump().items():
        setattr(db_lesson, key, value)
    
    db.commit()
    db.refresh(db_lesson)
    return db_lesson


@router.delete("/{lesson_id}")
def delete_lesson(lesson_id: int, db: Session = Depends(get_db)):
    """Удалить урок."""
    db_lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not db_lesson:
        raise HTTPException(status_code=404, detail="Урок не найден")
    
    db.delete(db_lesson)
    db.commit()
    return {"message": "Урок удалён"}
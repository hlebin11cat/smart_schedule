import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Lesson
from app.schemas import LessonCreate, LessonResponse
from app.routers.pskgu_parser import parse_pskgu_schedule, convert_to_lesson_format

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
    """Получить все уроки пользователя (дни — полными названиями для фронта)."""
    lessons = db.query(Lesson).filter(Lesson.user_id == user_id).all()

    day_mapping = {
        'ПНД': 'Понедельник', 'ВТР': 'Вторник', 'СРД': 'Среда',
        'ЧТВ': 'Четверг', 'ПТН': 'Пятница', 'СБТ': 'Суббота', 'ВСР': 'Воскресенье',
    }

    result = []
    for lesson in lessons:
        item = LessonResponse.model_validate(lesson)
        item.day_of_week = day_mapping.get(lesson.day_of_week, lesson.day_of_week)
        result.append(item)
    return result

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

@router.post("/import-pskgu")
def import_from_pskgu(
    user_id: int,
    group_id: str,
    weeks_ahead: int = 2,
    db: Session = Depends(get_db)
):
    """Импортировать расписание с сайта ПсковГУ."""
    try:
        raw_lessons = parse_pskgu_schedule(group_id, weeks_ahead)
        
        if not raw_lessons:
            raise HTTPException(
                status_code=404,
                detail=f"Расписание для группы {group_id} не найдено"
            )
        
        lessons_data = convert_to_lesson_format(raw_lessons)
        
        created_count = 0
        errors = []
        
        for lesson_data in lessons_data:
            try:
                existing = db.query(Lesson).filter(
                    Lesson.user_id == user_id,
                    #Lesson.day_of_week == lesson_data['day_of_week'],
                    Lesson.date == lesson_data['date'], 
                    Lesson.lesson_number == lesson_data['lesson_number']
                ).first()
                
                if existing:
                    errors.append(
                        f"Урок {lesson_data['day_of_week']} #{lesson_data['lesson_number']} уже существует"
                    )
                    continue
                
                lesson = Lesson(user_id=user_id, **lesson_data)
                db.add(lesson)
                created_count += 1
                
            except Exception as e:
                errors.append(f"Ошибка при создании урока: {str(e)}")
        
        if created_count > 0:
            db.commit()
        
        return {
            "created": created_count,
            "total_parsed": len(lessons_data),
            "errors": errors
        }
        
    except requests.RequestException as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при загрузке расписания: {str(e)}"
        )
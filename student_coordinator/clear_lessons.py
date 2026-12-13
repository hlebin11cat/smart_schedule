from app.database import SessionLocal
from app.models import Lesson, TaskLink, Task

db = SessionLocal()
try:
    db.query(TaskLink).delete()
    db.query(Task).delete()
    db.query(Lesson).delete()
    db.commit()
    print("Уроки и задачи удалены. Пользователи остались.")
finally:
    db.close()
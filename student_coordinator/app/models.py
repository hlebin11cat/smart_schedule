from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    group_number = Column(String, nullable=True)
    city = Column(String, default="Москва")

    lessons = relationship("Lesson", back_populates="user", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    advice = relationship("Advice", back_populates="author", cascade="all, delete-orphan")


class Lesson(Base):
    __tablename__ = "lessons"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(String, nullable=True)   # ← НОВОЕ: "2026-12-14"
    day_of_week = Column(String, nullable=False)
    lesson_number = Column(Integer, nullable=False)
    subject = Column(String, nullable=False)
    room = Column(String, nullable=True)
    teacher = Column(String, nullable=True)
    user = relationship("User", back_populates="lessons")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    deadline = Column(DateTime, nullable=True)
    is_done = Column(Boolean, default=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=True)

    user = relationship("User", back_populates="tasks")
    links = relationship("TaskLink", back_populates="task", cascade="all, delete-orphan")


class TaskLink(Base):
    __tablename__ = "task_links"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    url = Column(String, nullable=False)
    description = Column(String, nullable=True)

    task = relationship("Task", back_populates="links")

class Advice(Base):
    __tablename__ = "advice"
    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"))
    text = Column(String)
    tags = Column(String)
    target_group = Column(String, default="all")

    author = relationship("User", back_populates="advice")
    reactions = relationship("Reaction", back_populates="advice", cascade="all, delete-orphan")

class Reaction(Base):
    __tablename__ = "reactions"
    id = Column(Integer, primary_key=True, index=True)
    advice_id = Column(Integer, ForeignKey("advice.id", ondelete="CASCADE"))
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    emoji = Column(String, nullable=False)
    
    advice = relationship("Advice", back_populates="reactions")
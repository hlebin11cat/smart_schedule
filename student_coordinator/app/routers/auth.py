import hashlib
import hmac
import base64
import os
import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import RegistrationUser, UserLogin, ResponseToken, ResponseUser

router = APIRouter(prefix="/auth", tags=["auth"])

SECRET_KEY = "super_secret_student_coordinator_key_2026"

def hash_password(password: str) -> str:
    """Хэширует пароль с солью"""
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    return salt.hex() + ':' + pwd_hash.hex()

def verify_password(stored_password: str, provided_password: str) -> bool:
    """Проверяет пароль"""
    try:
        salt_hex, pwd_hash_hex = stored_password.split(':')
        salt = bytes.fromhex(salt_hex)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', provided_password.encode(), salt, 100000)
        return pwd_hash.hex() == pwd_hash_hex
    except Exception:
        return False

def create_token(user_id: int) -> str:
    """Создает простой защищенный токен"""
    payload = f"{user_id}:{int(time.time()) + 86400}"
    signature = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    token = base64.b64encode(f"{payload}:{signature}".encode()).decode()
    return token

@router.post("/register", response_model=ResponseUser)
def register(user: RegistrationUser, db: Session = Depends(get_db)):
    """Регистрация нового студента"""

    if len(user.password) < 8:
        raise HTTPException(status_code=400, detail="Пароль должен быть не короче 8 символов")

    has_digit = False
    for elem in user.password:
        if elem.isdigit():
            has_digit = True
            break

    if not has_digit:
        raise HTTPException(status_code=400, detail="Пароль должен содержать хотя бы одну цифру")

    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")
    
    hashed_pw = hash_password(user.password)
    
    db_user = User(
        username=user.username,
        hashed_password=hashed_pw,
        group_number=user.group_number,
        city=user.city
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=ResponseToken)
def login(user: UserLogin, db: Session = Depends(get_db)):
    """Вход в систему и получение токена"""
    db_user = db.query(User).filter(User.username == user.username).first()

    if not db_user or not verify_password(db_user.hashed_password, user.password):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    
    token = create_token(db_user.id)
    return {"token": token, "user_id": db_user.id}

def decode_token(token: str):
    try:
        decoded_text = base64.b64decode(token).decode()
        payload, signature = decoded_text.split(':')
        expected_sig = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if signature != expected_sig:
            return None
        user_id_str, exp_time = payload.split(':')
        if int(exp_time) < int(time.time()):
            return None
        return int(user_id_str)
    except:
        return None
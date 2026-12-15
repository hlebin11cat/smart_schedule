from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Advice, User, Reaction
from app.schemas import CreateAdvice, ResponseAdvice, CreateReaction, ResponseReaction

ALLOWED_EMOJIS = ["👍", "👎", "❤️", "🔥", "😂", "😮", "😢", "🎉"]

router = APIRouter(prefix="/advice", tags=["advice"])

@router.post("/", response_model=ResponseAdvice)
def create_advice(user_id: int, advice: CreateAdvice, db: Session = Depends(get_db)):
    db_advice = Advice(author_id=user_id, **advice.model_dump())
    db.add(db_advice)
    db.commit()
    db.refresh(db_advice)
    return db_advice

@router.get("/", response_model=list[ResponseAdvice])
def get_advice_for_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    all_advice = db.query(Advice).all()
    result = []
    
    for adv in all_advice:
        if adv.target_group == "all" or adv.target_group == user.group_number:
            adv.reactions = db.query(Reaction).filter(Reaction.advice_id == adv.id).all()
            result.append(adv)
            
    return result

@router.delete("/{advice_id}")
def delete_advice(advice_id: int, user_id: int, db: Session = Depends(get_db)):
    db_advice = db.query(Advice).filter(Advice.id == advice_id).first()
    if not db_advice:
        raise HTTPException(status_code=404, detail="Совет не найден")
    
    if db_advice.author_id != user_id:
        raise HTTPException(status_code=403, detail="Ты не автор этого совета")
    
    db.delete(db_advice)
    db.commit()
    return {"message": "Совет удален"}

@router.post("/{advice_id}/react", response_model=ResponseReaction)
def add_reaction(advice_id: int, user_id: int, reaction: CreateReaction, db: Session = Depends(get_db)):

    if reaction.emoji not in ALLOWED_EMOJIS:
        raise HTTPException(status_code=400, detail="Такой реакции нет в наборе!")

    existing = db.query(Reaction).filter(
        Reaction.advice_id == advice_id,
        Reaction.user_id == user_id,
        Reaction.emoji == reaction.emoji
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Ты уже ставил эту реакцию!")

    advice = db.query(Advice).filter(Advice.id == advice_id).first()
    if not advice:
        raise HTTPException(status_code=404, detail="Совет не найден")
    
    db_reaction = Reaction(advice_id=advice_id, user_id=user_id, emoji=reaction.emoji)
    db.add(db_reaction)
    db.commit()
    db.refresh(db_reaction)
    return db_reaction

@router.delete("/{advice_id}/react/{reaction_id}")
def remove_reaction(advice_id: int, reaction_id: int, user_id: int, db: Session = Depends(get_db)):
    db_reaction = db.query(Reaction).filter(
        Reaction.id == reaction_id,
        Reaction.advice_id == advice_id
    ).first()
    
    if not db_reaction:
        raise HTTPException(status_code=404, detail="Реакция не найдена")
    
    if db_reaction.user_id != user_id:
        raise HTTPException(status_code=403, detail="Это не твоя реакция!")
    
    db.delete(db_reaction)
    db.commit()
    return {"message": "Реакция удалена"}

@router.get("/{advice_id}/reactions")
def get_reactions(advice_id: int, db: Session = Depends(get_db)):
    reactions = db.query(Reaction).filter(Reaction.advice_id == advice_id).all()
    return reactions
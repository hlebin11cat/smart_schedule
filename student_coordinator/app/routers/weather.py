import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/weather", tags=["weather"])

API_KEY = "16c8fba1839fc9973ffce6b121788de1"

class WeatherResponse(BaseModel):
    city: str
    temperature: float
    description: str
    icon: str

@router.get("/", response_model=WeatherResponse)
def get_weather():
    """Получить погоду в Пскове"""
    url = f"https://api.openweathermap.org/data/2.5/weather?q=Pskov&appid={API_KEY}&units=metric&lang=ru"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return {
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "description": data["weather"][0]["description"],
            "icon": data["weather"][0]["icon"]
        }
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=500, detail="Не удалось получить погоду")
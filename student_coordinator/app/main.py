from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.database import engine, Base
from app.routers import auth, lessons, tasks, weather, advice

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Умное расписание")

app.include_router(auth.router)
app.include_router(lessons.router)
app.include_router(tasks.router)
app.include_router(weather.router)
app.include_router(advice.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
def main_page():
    with open("index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
async def health_check():
    return {"status": "ok"}
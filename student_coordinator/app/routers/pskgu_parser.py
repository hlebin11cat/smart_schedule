import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional


def parse_pskgu_schedule(group_id: str, weeks_ahead: int = 2) -> List[Dict]:
    """
    Парсит расписание с сайта rasp.pskgu.ru для указанной группы.
    
    Args:
        group_id: Номер группы (например, "029204")
        weeks_ahead: Сколько недель вперёд парсить (по умолчанию 2)
    
    Returns:
        Список словарей с информацией о парах
    """
    
    url = f"https://rasp.pskgu.ru/groups/{group_id}.html"
    
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    html_content = response.content.decode('utf-8', errors='replace')
    soup = BeautifulSoup(html_content, 'html.parser')
    
    day_rows = soup.find_all('tr', class_='schedule-day-row')
    
    lessons = []
    target_date = datetime.now().date()
    
    for row in day_rows:
        date_str = row.get('data-schedule-date-iso')
        if not date_str:
            continue
        try:
            lesson_date = datetime.fromisoformat(date_str).date()
        except ValueError:
            continue
        
        days_diff = (lesson_date - target_date).days
        if days_diff < 0 or days_diff > weeks_ahead * 7:
            continue
        
        day_name = row.get('data-schedule-day-name', '').rstrip(',')
        lesson_cells = row.find_all('td', class_='lesson')
        
        for cell in lesson_cells:
            pair_index = cell.get('data-pair-index')
            if not pair_index:
                continue
            
            subject_div = cell.find('div', class_='lessonsubject')
            teacher_div = cell.find('div', class_='lessonprep')
            room_div = cell.find('div', class_='lessonaud')
            type_div = cell.find('div', class_='lessontype')
            subject = subject_div.get_text(separator=' ', strip=True) if subject_div else None
            teacher = teacher_div.get_text(separator=' ', strip=True) if teacher_div else None
            room = room_div.get_text(separator=' ', strip=True) if room_div else None
            lesson_type = type_div.get_text(separator=' ', strip=True) if type_div else None
            
            if not subject:
                continue
            
            lessons.append({
                'date': lesson_date.isoformat(),
                'day_of_week': day_name,
                'lesson_number': int(pair_index),
                'subject': subject,
                'teacher': teacher,
                'room': room,
                'type': lesson_type
            })
    
    return lessons


def convert_to_lesson_format(lessons: List[Dict]) -> List[Dict]:
    """
    Конвертирует распарсенные данные в формат для создания Lesson в БД.
    
    Args:
        lessons: Список словарей от parse_pskgu_schedule
    
    Returns:
        Список словарей в формате LessonCreate
    """
    
    result = []
    for lesson in lessons:
        result.append({
            'date': lesson['date'],
            'day_of_week': lesson['day_of_week'],
            'lesson_number': lesson['lesson_number'],
            'subject': lesson['subject'],
            'room': lesson['room'],
            'teacher': lesson['teacher']
        })
    
    return result
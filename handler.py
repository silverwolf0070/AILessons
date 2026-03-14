import requests
from datetime import datetime

from Api import API_KEY
import db
import spacy
import patterns

nlp = spacy.load("ru_core_news_sm")


# def handle_message(text):
#     doc = nlp(text)
#     city = None
#
#     for ent in doc.ents:
#         if ent.label_ in ["GPE", "LOC"]:
#             city = ent[0].lemma_
#
#     if any(token.lemma_ == "погода" for token in doc) and city:
#         return _get_weather(city)
#
#     for pattern, hand in patterns.patterns:
#         match = pattern.search(text)
#         if match:
#             return hand(match)

    # return "В душе не чаю"


# def handle_weather(match):
#     city = match.group(1)
#     return _get_weather(city)


def handle_greetings(match):
    name = db.get_user(0)
    if name:
        return f"Приветствую {name}"
    else:
        return "Здарова!"


def handle_farewell(match):
    name = db.get_user(0)
    if name:
        return f"Прощай {name}"
    else:
        return "ББ"


def handle_addition(match):
    a = float(match.group(1))
    b = float(match.group(2))
    return f"Результат: {a + b}"


def get_weather(city, date):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "ru"
    }

    response = requests.get(url, params)
    print(response)

    try:
        response = requests.get(url, params)
        response.raise_for_status()
    except requests.RequestException:
        return "Ошибка соединения"

    if response.status_code != 200:
        return "Не удалось получить данные о погоде"

    data = response.json()
    target_date = date.date()

    for item in data["list"]:
        forecast_time = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S")

        if forecast_time.date() == target_date:
            temp = item["main"]["temp"]
            description = item["weather"][0]["description"]
            wind = item["wind"]["speed"]

            return (
                f"Погода в городе {city} на {date}:\n"
                f"Температура: {temp}°C\n"
                f"Описание: {description}\n"
                f"Скорость ветра: {wind} м/с"
            )

    return "Нет прогноза на эту дату (доступно только 5 дней)"


def handle_remember_me(match):
    name = match.group(1)
    db.save_user(0, name)
    return f"Я запомнил тебя, {name}"

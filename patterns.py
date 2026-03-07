import re
import handler

patterns = [
    (re.compile(r"^(привет|здравствуй|добрый день|здарова|хай)$", re.IGNORECASE), handler.handle_greetings),
    (re.compile(r"^(чао|пока|до свидания)$",  re.IGNORECASE), handler.handle_farewell),
    # (re.compile(f"^погода в ([а-яА-Яa-zA-z\-]+)", re.IGNORECASE), handler.handle_weather),
    (re.compile(r"^(\d+)\s*\+\s*(\d+)$", re.IGNORECASE), handler.handle_addition),
    (re.compile(r"^меня зовут ([а-яА-Яa-zA-z\-]+)", re.IGNORECASE), handler.handle_remember_me),
]

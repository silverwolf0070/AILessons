import patterns
import handler
from log import log_message
import db
from enum import Enum
import spacy
import dateparser
import joblib
import torch
from transformers import  AutoTokenizer, AutoModelForSequenceClassification
from datetime import  datetime
from speaker import speak
from type_writer import type_writer
from speechRecon import Recogn


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Используется {device}")



MODEL_PATH = "intent_model"
tokenizers = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.to(device)
model.eval()

nlp = spacy.load("ru_core_news_sm")

label_map = {
    0:"Greeting",
    1:"Goodbye",
    3:"SetName",
    2:"WeatherQuery",
    4:"GetTime",
    5:"GetDate",
    6:"BotInfo",
    7:"SmallTalk"
}

class State(Enum):
    START = 0
    WAIT_CITY = 1
    WAIT_DATE = 2
    SET_NAME = 3
    WAIT_NAME = 4

# class TextPreprocessor(BaseEstimator, TransformerMixin):
#     def __init__(self, nlp):
#         self.nlp = nlp
#
#     def fit(self, X, y=None):
#         return self
#
#     def transform(self, X):
#         return [
#             " ".join(
#                 token.lemma_
#                 for token in self.nlp(text)
#                 if not token.is_stop and not token.is_punct
#             )
#             for text in X
#         ]

#speaker module



class ChatBot:
    def __init__(self):
        self.patterns = []
        self.register_patterns()
        self.state = State.START
        self.city = None
        self.date = None
        self.model = joblib.load("word_model.pkl")

    def register_patterns(self):
        self.patterns = patterns.patterns

    def predict(self, text):
        inputs = tokenizers(text, return_tensors="pt", truncation=True)
        inputs = {k:v.to(device) for k,v in inputs.items()}


        with torch.no_grad():
            outputs = model(**inputs)

        logits = outputs.logits
        predicted_class = torch.argmax(logits, dim=1).item()
        probs = torch.softmax(logits, dim=1)
        confidence = probs.max().item()
        print(label_map[predicted_class], confidence)
        return label_map[predicted_class], confidence

    def FSM_work(self, message):
        doc = nlp(message)
        match self.state:
            case State.WAIT_CITY:
                for ent in doc.ents:
                    if ent.label_ in ["GPE", "LOC"]:
                        self.city = ent[0].lemma_
                        self.state = State.WAIT_DATE
                        return self.process(message)
                return "В каком городе?"
            case State.WAIT_DATE:
                keywords = ["сегодня", "завтра", "послезавтра"]
                for ent in doc.ents:
                    if ent.label_ == "DATE":
                        self.date = dateparser.parse(ent.text, languages=['ru'])
                        self.state = State.START
                        return handler.get_weather(self.city, self.date)
                for word in keywords:
                    if word in message.lower():
                        self.date = dateparser.parse(word, languages=["ru"])
                        self.state = State.START
                        return handler.get_weather(self.city, self.date)
                return "На какую дату?"
            case State.SET_NAME:
                name = None
                for ent in doc.ents:
                    if ent.label_ == "PER":
                        name = ent.lemma_
                        break
                if name:
                    self.state = State.START
                    return handler.handle_remember_me(name)
                else:
                    self.state = State.WAIT_NAME
                    return "Пожалуйста, скажите как мне к вам обращаться"
            case State.WAIT_NAME:
                name = message
                self.state = State.START
                return handler.handle_remember_me(name)


    def process(self, message):
        # return handler.handle_message(message)
        if self.state != State.START:
            return self.FSM_work(message)
        intent, conf = self.predict(message)

        if conf < 0.5:
            return "Извините, я не понял ваш запрос"

        match intent:
            case "Greeting":
                return handler.handle_greetings(None)
            case "Goodbye":
                return handler.handle_farewell(None)
            case "SetName":
                self.state = State.SET_NAME
                return self.process(message)
            case "WeatherQuery":
                self.state = State.WAIT_CITY
                return self.process(message)
            case "GetTime":
                return  f"Сейчас {datetime.now().strftime('%H:%M')}"
            case "GetDate":
                return datetime.now().strftime('%d.%m.%Y')
            case "BotInfo":
                return ("Оооо, я много чего умею, почти что как Джарвис из Железного-человека.\nСейчас я умею узнавать прогноз погоды на ближайшие дни, а так-же "
                        "узнавать дату и время. Мой создатель обещает добавить еще несколько крутых функций в скором времени (возможно даже синтез речи).\n"
                        "Следи за обновлениями!!!")
            case "SmallTalk":
                return "Неплохо, живу не тужу. Как астролог, гадаю на погоду"








if __name__ == "__main__":
    chat = ChatBot()
    db.init_db()
    while True:
        user_input = Recogn()
        if not user_input:
            continue
        print(fr"Вы: {user_input}")
        response = chat.process(user_input)
        log_message(user_input, response)
        print("Д.Ж.А.Р.В.И.С.: ", end="", flush= False) #Добрый Живой Автономный Роботизированный Всесторонний Искусственный Специалист
        speak(response)
        type_writer(response)
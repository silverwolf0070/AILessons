import patterns
import handler
from log import log_message
import db
from enum import Enum
import spacy
import dateparser
import joblib
from sklearn.base import BaseEstimator, TransformerMixin
from TextPreprocessor import TextPreprocessor

nlp = spacy.load("ru_core_news_sm")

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
        probabilities = self.model.predict_proba([text])
        confidence = max(probabilities[0])
        intent = self.model.predict([text])[0]
        return intent, confidence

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
        intent, confidence = self.predict(message)
        # print(intent, confidence)
        if confidence <= 0.32:
            return "Я не совсем понял, что вы имели ввиду, попробуйте сказать по другому"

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








if __name__ == "__main__":
    chat = ChatBot()
    db.init_db()
    while True:
        user_input = input("Вы: ")
        response = chat.process(user_input)
        log_message(user_input, response)
        print("Бот: ", response)
import patterns
import handler
from log import log_message
import db
from enum import Enum
import spacy
import dateparser

nlp = spacy.load("ru_core_news_sm")

class State(Enum):
    START = 0
    WAIT_CITY = 1
    WAIT_DATE = 2

class ChatBot:
    def __init__(self):
        self.patterns = []
        self.register_patterns()
        self.state = State.START
        self.city = None
        self.date = None

    def register_patterns(self):
        self.patterns = patterns.patterns

    def process(self, message):
        # return handler.handle_message(message)
        doc = nlp(message)
        match self.state:
            case State.START:
                self.city = None
                self.date = None

                # for ent in doc.ents:
                #     if ent.label_ in ["GPE", "LOC"]:
                #         city = ent[0].lemma_

                if any(token.lemma_ == "погода" for token in doc):
                    self.state = State.WAIT_CITY
                    return self.process(message)

                for pattern, hand in self.patterns:
                    match = pattern.search(message)
                    if match:
                        return hand(match)

                return "В душе не чаю"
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
                    if word in message:
                        self.date = dateparser.parse(word, languages=["ru"])
                        self.state = State.START
                        return  handler.get_weather(self.city, self.date)
                return "На какую дату?"






if __name__ == "__main__":
    chat = ChatBot()
    db.init_db()
    while True:
        user_input = input("Вы: ")
        response = chat.process(user_input)
        log_message(user_input, response)
        print("Бот: ", response)
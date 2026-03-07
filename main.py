import patterns
import handler
from log import log_message
import db


class ChatBot:
    def __init__(self):
        self.patterns = []
        self.register_patterns()

    def register_patterns(self):
        self.patterns = patterns.patterns

    def process(self, message):
        return handler.handle_message(message)




if __name__ == "__main__":
    chat = ChatBot()
    db.init_db()
    while True:
        user_input = input("Вы: ")
        response = chat.process(user_input)
        log_message(user_input, response)
        print("Бот: ", response)
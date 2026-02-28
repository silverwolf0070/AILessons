from datetime import datetime
import db

def log_message(user, bot):
    db.log(0, user, bot)
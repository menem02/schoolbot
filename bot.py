from databeise import DatabaseManager
import telebot
from config import DATABASE , TOKEN
db = DatabaseManager(DATABASE)


bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    db.add_user(
        telegram_id=message.from_user.id,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        username=message.from_user.username
    )

    bot.send_message(message.chat.id,'du bist schon regestriert')


bot.polling()
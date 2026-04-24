import telebot
import os
import time
import psutil
from telebot import types

# Получаем токен из переменных окружения (в панели Relax Dev добавь TOKEN)
TOKEN = os.getenv('TOKEN')

if not TOKEN:
    print("Ошибка: Переменная окружения TOKEN не задана!")
    exit(1)

bot = telebot.TeleBot(TOKEN)

# Функция для создания главного меню
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton('🚀 Статус сервера')
    btn2 = types.KeyboardButton('🤖 О боте')
    btn3 = types.KeyboardButton('⚙️ Помощь')
    markup.add(btn1, btn2, btn3)
    return markup

# Обработка команды /start
@bot.message_handler(commands=['start'])
def start(message):
    welcome_text = (
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я твой демонстрационный бот, запущенный на **Relax Dev**.\n"
        "У меня в распоряжении 2 CPU и 2 ГБ оперативной памяти."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu(), parse_mode='Markdown')

# Обработка текстовых кнопок
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if message.text == '🚀 Статус сервера':
        # Собираем данные о системе
        cpu_usage = psutil.cpu_percent()
        ram = psutil.virtual_memory()
        
        status_text = (
            "📊 **Текущие ресурсы проекта:**\n\n"
            f"🔹 Загрузка CPU: {cpu_usage}%\n"
            f"🔹 RAM использовано: {ram.percent}%\n"
            f"🔹 Свободно памяти: {ram.available // (1024*1024)} МБ из 2048 МБ\n"
            "✅ Система работает стабильно."
        )
        bot.send_message(message.chat.id, status_text, parse_mode='Markdown')

    elif message.text == '🤖 О боте':
        bot.send_message(message.chat.id, "Я написан на Python (telebot) и развернут через автоматический CI/CD Relax Dev.")

    elif message.text == '⚙️ Помощь':
        bot.send_message(message.chat.id, "Просто нажимай на кнопки в меню, чтобы получить информацию о сервере.")
    
    else:
        bot.reply_to(message, f"Ты сказал: {message.text}. Используй меню для управления!", reply_markup=main_menu())

# Запуск с защитой от конфликтов (409)
def run_bot():
    while True:
        try:
            print("Бот запускается...")
            # Удаляем вебхуки перед стартом (решает проблему 409)
            bot.remove_webhook()
            time.sleep(1)
            
            # infinity_polling сам делает рестарты при мелких ошибках сети
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            print(f"Произошла ошибка: {e}")
            # Если возник конфликт 409 или ошибка сети, ждем 5 сек и пробуем снова
            time.sleep(5)

if __name__ == "__main__":
    run_bot()

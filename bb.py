import telebot
from telebot import types
import os

TOKEN = '7123414645:AAF6pa7cd9UpFTObtRMPjPU8izdia00Pe6I'
ADMIN_ID = 2053582449  # Заменить на свой Telegram ID
bot = telebot.TeleBot(TOKEN)

# Меню
MENU = {
    "🍝 Итальянская кухня": [
        ("Пицца с вялеными томатами", "images/pizza.jpg", 18),
        ("Паста карбонара", "images/carbonara.jpg", 16),
        ("Паста с вялеными томатами", "images/pasta_tomatoes.jpg", 15),
        ("Ленивая лазанья", "images/lasagna.jpg", 17),
        ("Паста альфредо", "images/alfredo.jpg", 16),
        ("Домашнее болоньезе", "images/bolognese.jpg", 17),
        ("Булкап чикен паста", "images/bulk_up.jpg", 18)
    ],
    "🍔 Бургеры и фастфуд": [
        ("Классические бургеры", "images/classic.jpg", 14),
        ("Биг Маки", "images/bigmac.jpg", 15),
        ("Куриные бургеры", "images/chicken.jpg", 13),
        ("Хот-доги", "images/hotdog.jpg", 12),
        ("Сосиски в тесте", "images/sausages.jpg", 11)
    ],
    "🌮 Мексиканская кухня": [
        ("Тако барбекю", "images/taco_bbq.jpg", 15),
        ("Тако", "images/taco.jpg", 14),
        ("Лепешка с фаршем и рисом", "images/flatbread.jpg", 13)
    ],
    "🥢 Азиатская кухня": [
        ("Жареный рис с овощами и курицей", "images/fried_rice.jpg", 15),
        ("Удон", "images/udon.jpg", 14),
        ("Фунчоза", "images/funchoza.jpg", 13),
        ("Классическая шаурма", "images/shaurma.jpg", 12),
        ("Шаурма от азиатки", "images/shaurma_asian.jpg", 13),
        ("Курица в кисло-сладком соусе", "images/sweet_sour.jpg", 14),
        ("Рис с курицей в соусе шрирача", "images/sriracha.jpg", 14),
        ("Томато рис", "images/tomato_rice.jpg", 15),
        ("Попкорн курица", "images/popcorn.jpg", 16)
    ],
    "🍲 Русская кухня": [
        ("Боул с ризони, курицей и овощами", "images/rice_bowl.jpg", 13),
        ("Картофельное пюре с котлетой/сосиской", "images/pureshka.jpg", 12),
        ("Жареная картошка", "images/fried_potatoes.jpg", 11),
        ("Гуляш с рисом", "images/goulash.jpg", 13),
        ("Плов", "images/plov.jpg", 14),
        ("Тефтели в томатном соусе", "images/meatballs.jpg", 13),
        ("Картошка с курицей в духовке", "images/potatoes_chicken.jpg", 14),
        ("Пастуший пирог", "images/pirog.jpg", 15),
        ("Пирожки с яйцом и луком", "images/pirozhki.jpg", 12)
    ],
    "🥣 Супы": [
        ("Сливочный", "images/cream.jpg", 12),
        ("Гаспачо", "images/gaspacho.jpg", 13)
    ],
    "🍗 Закуски и снэки": [
        ("Куриные стрипсы", "images/strips.jpg", 11),
        ("Рубленные котлеты от любимого", "images/cutlets.jpg", 12),
        ("Бутерброды с беконом", "images/sandwiches.jpg", 10)
    ],
    "🍰 Десерты и выпечка": [
        ("Печенье 'Красный бархат'", "images/red_velvet.jpg", 9),
        ("Банановый хлеб", "images/banana_choco_bread.jpg", 10),
        ("Печенье с шоколадной крошкой", "images/chocolate_chip.jpg", 9)
    ]
}

# Список всех блюд по индексу
all_items = []
for category_items in MENU.values():
    all_items.extend(category_items)

cart = {}

def send_start_photo(chat_id):
    text = "Привет Любимый! Сосет? Тогда заказывай!"
    photo_path = "images/start_photo.jpg"
    try:
        with open(photo_path, 'rb') as photo:
            bot.send_photo(chat_id, photo, caption=text)
    except Exception as e:
        bot.send_message(chat_id, text + "\n(Не удалось загрузить фото)")

def send_order_confirm_photo(chat_id):
    text = "Заказ принят! Пожалуйста оплатите прямо сейчас!"
    photo_path = "images/order_confirm.jpg"
    try:
        with open(photo_path, 'rb') as photo:
            bot.send_photo(chat_id, photo, caption=text)
    except Exception as e:
        bot.send_message(chat_id, text + "\n(Не удалось загрузить фото)")

@bot.message_handler(commands=['start'])
def start(message):
    send_start_photo(message.chat.id)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for category in MENU:
        markup.add(category)
    markup.add("🛒 Посмотреть корзину")
    bot.send_message(message.chat.id, "Выбери категорию:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in MENU)
def show_items(message):
    for idx, (name, photo, price) in enumerate(MENU[message.text]):
        full_idx = all_items.index((name, photo, price))  # общий индекс
        caption = f"{name}\nЦена: {price} поцелуйчиков 💋"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Добавить в корзину", callback_data=f"add:{full_idx}"))
        try:
            with open(photo, 'rb') as photo_file:
                bot.send_photo(message.chat.id, photo_file, caption=caption, reply_markup=markup)
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Фото не найдено для: {name}\nПуть: {photo}\nОшибка: {e}")

@bot.callback_query_handler(func=lambda call: call.data.startswith("add"))
def add_to_cart(call):
    idx = int(call.data.split(":")[1])
    name, _, price = all_items[idx]
    user_id = call.from_user.id
    cart.setdefault(user_id, []).append((name, price))
    bot.answer_callback_query(call.id, text=f"Добавлено: {name}")

@bot.message_handler(func=lambda message: message.text == "🛒 Посмотреть корзину")
def view_cart(message):
    user_id = message.from_user.id
    items = cart.get(user_id, [])
    if not items:
        bot.send_message(message.chat.id, "🛒 Ваша корзина пуста.")
        return

    text = "🛍️ Ваша корзина:\n\n"
    markup = types.InlineKeyboardMarkup()
    total = 0
    for idx, (name, price) in enumerate(items):
        text += f"{idx + 1}. {name} — {price} поцелуйчиков 💋\n"
        markup.add(types.InlineKeyboardButton(f"❌ Удалить: {name}", callback_data=f"remove:{idx}"))
        total += price

    text += f"\n💰 Итого: {total} поцелуйчиков 💋"
    markup.add(types.InlineKeyboardButton("📤 Отправить заказ админу", callback_data="send_to_admin"))
    bot.send_message(message.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("remove"))
def remove_from_cart(call):
    idx = int(call.data.split(":")[1])
    user_id = call.from_user.id
    if user_id in cart and 0 <= idx < len(cart[user_id]):
        removed_item = cart[user_id].pop(idx)
        bot.answer_callback_query(call.id, text=f"Удалено: {removed_item[0]}")

    items = cart.get(user_id, [])
    if not items:
        bot.edit_message_text(chat_id=call.message.chat.id,
                              message_id=call.message.message_id,
                              text="🛒 Ваша корзина пуста.",
                              reply_markup=None)
    else:
        text = "🛍️ Ваша корзина:\n\n"
        markup = types.InlineKeyboardMarkup()
        total = 0
        for i, (name, price) in enumerate(items):
            text += f"{i + 1}. {name} — {price} поцелуйчиков 💋\n"
            markup.add(types.InlineKeyboardButton(f"❌ Удалить: {name}", callback_data=f"remove:{i}"))
            total += price
        text += f"\n💰 Итого: {total} поцелуйчиков 💋"
        markup.add(types.InlineKeyboardButton("📤 Отправить заказ админу", callback_data="send_to_admin"))

        bot.edit_message_text(chat_id=call.message.chat.id,
                              message_id=call.message.message_id,
                              text=text,
                              reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "send_to_admin")
def send_to_admin(call):
    user_id = call.from_user.id
    items = cart.get(user_id, [])
    if not items:
        bot.answer_callback_query(call.id, text="Корзина пуста")
        return

    total = sum(price for _, price in items)
    order_text = "\n".join([f"{i+1}. {name} — {price}💋" for i, (name, price) in enumerate(items)])
    order_text = f"📥 Новый заказ от @{call.from_user.username or 'пользователя'}:\n\n{order_text}\n\n💰 Итого: {total} поцелуйчиков 💋"

    try:
        bot.send_message(ADMIN_ID, order_text)
        send_order_confirm_photo(call.message.chat.id)  # Отправляем фото с сообщением об оплате
        cart[user_id] = []
    except Exception as e:
        bot.send_message(call.message.chat.id, f"❌ Не удалось отправить заказ. Ошибка: {e}")

    bot.answer_callback_query(call.id)

print("Бот запущен...")
bot.polling(none_stop=True)

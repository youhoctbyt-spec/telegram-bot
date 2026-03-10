import os
from aiogram import Bot, Dispatcher
import asyncio

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(commands=["start"])
async def start(message):
    await message.answer("Бот работает ✅")

async def main():
    await dp.start_polling(bot)

asyncio.run(main())PRICE = 4  # стоимость одной выполненной задачи

# Очередь задач и балансы пользователей
tasks = []
balances = {}

# Клавиатура для пользователей
start_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton("Отправить заявку")],
        [KeyboardButton("Мой отчет")]
    ],
    resize_keyboard=True
)

# Кнопки для админа
admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton("Принять", callback_data="accept")],
    [InlineKeyboardButton("Отклонить", callback_data="reject")]
])

# Старт бота
@dp.message(commands=["start"])
async def start(message: types.Message):
    await message.answer("Бот заявок запущен ✅", reply_markup=start_keyboard)

# Пользователь хочет отчет
@dp.message(lambda m: m.text == "Мой отчет")
async def report(message: types.Message):
    bal = balances.get(message.from_user.id, 0)
    await message.answer(f"Ваш заработок: {bal}$")

# Пользователь отправляет задачу
@dp.message(lambda m: m.text == "Отправить заявку")
async def ask_task(message: types.Message):
    await message.answer("Отправьте текст задачи")

# Получаем текст задачи
@dp.message()
async def receive_task(message: types.Message):
    if message.text in ["Отправить заявку", "Мой отчет"]:
        return
    user_id = message.from_user.id
    task_text = message.text
    tasks.append((user_id, task_text))

    # Отправляем задачу администратору
    await bot.send_message(
        ADMIN_ID,
        f"Новая задача:\n\n{task_text}\n\nUser: {user_id}",
        reply_markup=admin_keyboard
    )
    await message.answer("Задача отправлена ✅")

# Админ принимает задачу
@dp.callback_query(lambda c: c.data == "accept")
async def accept_task(callback: types.CallbackQuery):
    text = callback.message.text
    user_id = int(text.split("User: ")[1])
    balances.setdefault(user_id, 0)
    balances[user_id] += PRICE
    await bot.send_message(user_id, f"Задача принята ✅\nНачислено {PRICE}$")
    await callback.message.edit_text("Задача выполнена ✅")
    await callback.answer()

# Админ отклоняет задачу
@dp.callback_query(lambda c: c.data == "reject")
async def reject_task(callback: types.CallbackQuery):
    text = callback.message.text
    user_id = int(text.split("User: ")[1])
    await bot.send_message(user_id, "Задача отклонена ❌")
    await callback.message.edit_text("Задача отклонена ❌")
    await callback.answer()

# Админ-панель
@dp.message(commands=["admin"])
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    total = sum(balances.values())
    users = len(balances)
    text = f"""
Админ-панель

Пользователей: {users}
Всего начислено: {total}$
Очередь задач: {len(tasks)}
"""
    await message.answer(text)

# Дневной отчет
@dp.message(commands=["daily"])
async def daily_report(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    text = "Дневной отчет по пользователям:\n\n"
    for user, money in balances.items():
        text += f"{user} — {money}$\n"
    await message.answer(text)

# Запуск бота
async def main():
    await dp.start_polling(bot)

asyncio.run(main())

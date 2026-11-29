import datetime
import os
import random
import aiosqlite  # Добавили асинхронную библиотеку для работы с БД
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import discord
from discord.ext import commands
from google import genai
import asyncio
import aioconsole  # ИСПОЛЬЗУЕМ ДЛЯ АСИНХРОННОГО ВВОДА ИЗ ТЕРМИНАЛА
from dotenv import load_dotenv

load_dotenv(dotenv_path="keys.env")
import datetime
from google.genai import types
import os
import random
import aiosqlite  # Добавили асинхронную библиотеку для работы с БД
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import discord
from discord.ext import commands
from google import genai
import asyncio
import aioconsole  # ИСПОЛЬЗУЕМ ДЛЯ АСИНХРОННОГО ВВОДА ИЗ ТЕРМИНАЛА
from dotenv import load_dotenv
import json

load_dotenv(dotenv_path="keys.env")


TOKEN = os.getenv("BOT_TOKEN")
AI_API_KEY = os.getenv("API_KEY")

current_time = datetime.datetime.now().strftime("%H:%M")

# Настройка Discord-бота
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents, help_command=None)

# Инициализируем клиент НАПРЯМУЮ
ai_client = genai.Client(api_key = AI_API_KEY).aio

# ID каналов
JOKE_CHANNEL_ID = 1409242944069701672 # мемасики
CONSOLE_CHANNEL_ID = 1409238450347048962  # ид для вывода текста в канал (админка 1423637239706947584) (общалка основ 1409238450347048962)

DB_NAME = "bot_history.db"  # Название файла базы данных

PATH_TO_FOLDER = "./boykisserphoto"
MEMES_FOLDER = "memes"

# -------КОГИ----------
@bot.event
async def setup_hook():
    await bot.load_extension("roulette")  # Имя файла БЕЗ .py
    print("Модуль Рулетка успешно загружен!")



def split_text(text: str, limit: int = 1950) -> list[str]:
    chunks = []
    while len(text) > limit:
        # Ищем ближайший перенос строки, чтобы не резать слово пополам
        split_idx = text.rfind("\n", 0, limit)
        if split_idx == -1:
            split_idx = limit
        chunks.append(text[:split_idx])
        text = text[split_idx:].lstrip()
    if text:
        chunks.append(text)
    return chunks

boykisserlinks = [
    "https://wimg.rule34.xxx/thumbnails/6816/thumbnail_38e574a93d3165068a85e52e1ba00710.jpg?7780289",
    "https://wimg.rule34.xxx/thumbnails/4867/thumbnail_03cace13f9605fa4a2a080dcffd734da5100a2b5.jpg?9502817",
    "https://wimg.rule34.xxx/thumbnails/4432/thumbnail_b221f3e5445f586c8ff1c225161c2647.jpg?9226069",
    "https://wimg.rule34.xxx/thumbnails/3680/thumbnail_0aef0f04e26d929a4768b32aa0528f08.jpg?10625790",
    "https://wimg.rule34.xxx/thumbnails/465/thumbnail_d47ea7c10f4e2cd722a5de06ae80ce25.jpg?18538654",
    "https://wimg.rule34.xxx/thumbnails/2552/thumbnail_c9a1123666dc2ff4c3c5a5285b6ceb86.jpg?18645828",
    "https://wimg.rule34.xxx/thumbnails/3626/thumbnail_f6af1b7557d8c7cfdf1d3552da95b7ae.jpg?16978136",
    "https://wimg.rule34.xxx/thumbnails/1388/thumbnail_1a37117b409682f6aa40e36e036ab6c8.jpg?16028349",
    "https://wimg.rule34.xxx/thumbnails/4696/thumbnail_826fd1626d80b5f0645b7f4cf70f7ec9.jpg?15617142",
    "https://wimg.rule34.xxx/thumbnails/3678/thumbnail_d6f87cb57b29ee85b78ef4559aa6baac.jpg?13002534",
    "https://wimg.rule34.xxx/thumbnails/2666/thumbnail_e90d4f8b1e3f76fdcd0d49c1b1ec54c1.jpg?11410696",
    "https://wimg.rule34.xxx//images/1237/e80f30464be58e61bb0f36355ed12be6.jpeg?11148991",
    "https://wimg.rule34.xxx/thumbnails/1818/thumbnail_4d912da4d134b92860605eba4a06ee7f.jpg?10078159",
    "https://wimg.rule34.xxx//samples/4867/sample_03cace13f9605fa4a2a080dcffd734da5100a2b5.jpg?9502817",
    "https://wimg.rule34.xxx/thumbnails/6807/thumbnail_e69089d57af61f8ca35eaf545ee7bc8a.jpg?7771057",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSL9VY0a9_SpWZ0v7MogKc4T9olPmAmOMiykLJoAf8-mA&s=10",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQgxwRIfkgLnQUHPVYWX8eQLCkH2QkD9cRqxO-NNZf8fA&s=10",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQbxWXp5Lld7hTmiuc9Wc1L2hm5b7QSF7uazQoAnmKYlg&s=10",
    "https://wimg.rule34.xxx//images/1848/a01d8d0a9fa52bb0df210a4b4a3901c4.jpeg?11473629"
]

# Команды

@bot.command(name="boykisserlinks")
async def furrysend(ctx, amount: int = 1):
    # 1. Проверка на отрицательные числа или ноль
    if amount <= 0:
        await ctx.send("ахахахха продод как можно вводить 0 и меньше")
        return

    # 2. Защита сервера: ограничиваем максимальное количество до 20
    if amount > 20:
        await ctx.send("Ах ты проказник хотел сломать сервер фурятинкой? 20 макс")
        return

    # 3. Выбираем нужное количество случайных URL из вашего списка
    random_urls = random.choices(boykisserlinks, k=amount)

    for url in random_urls:
        # Оборачиваем в <>, чтобы скрыть текст ссылки и показать только картинку
        await ctx.send(f"<{url}>")

@bot.command(name = "pasta")
async def pasta(ctx):
    with open("jokes.json", "r", encoding="utf8") as file:
        data = json.load(file)
        joke = random.choice(list(data.values()))
        for i in range(0, len(joke), 2000): # резня по 2000 символов
            await ctx.send(joke[i:i + 2000])

@bot.command(name = "help")
async def helping(ctx):
    try:
        await ctx.message.delete()
    except(discord.Forbidden, discord.NotFound):
        pass
    await ctx.send("Вот мои команды:\n/ask [вопрос] - обратиться к ИИ\n/рулетка @пользователь - русская рулетка на мут\n/pasta - рандомная паста из реддита\n/boykisser [кол-во] - спамит фурри фото")



@bot.command(name="boykisser")
async def furrysend(ctx, amount: int = 1):
    # 1. Проверка на отрицательные числа или ноль
    if amount <= 0:
        await ctx.send("ахахахха продод как можно вводить 0 и меньше")
        return

    # 2. Защита сервера: ограничиваем максимальное количество до 20
    if amount > 50:
        await ctx.send("Ах ты проказник хотел сломать сервер фурятинкой? 50 макс")
        return

    # Проверяем, существует ли папка и есть ли в ней файлы
    if not os.path.exists(PATH_TO_FOLDER):
        await ctx.send("Ошибка: Папка с картинками не найдена на сервере!")
        return

        # Получаем список всех файлов в папке (картинки)
    all_images = [f for f in os.listdir(PATH_TO_FOLDER) if os.path.isfile(os.path.join(PATH_TO_FOLDER, f))]

    if not all_images:
        await ctx.send("В папке пока нет картинок :(")
        return

    # Корректируем k, если в папке картинок меньше, чем запросил пользователь
    # random.choices может дублировать файлы. Если хотите БЕЗ повторов, замените random.choices на random.sample
    actual_amount = min(amount, len(all_images))
    random_images = random.choices(all_images, k=actual_amount)

    # 3. Отправляем файлы в чат
    for img_name in random_images:
        img_path = os.path.join(PATH_TO_FOLDER, img_name)

        # Открываем файл и оборачиваем его в объект discord.File
        with open(img_path, 'rb') as f:
            picture = discord.File(f)
            await ctx.send(file=picture)

@bot.command(name = "abuss")
async def jokining(ctx):
    try:
        await ctx.message.delete()
    except(discord.Forbidden, discord.NotFound):
        pass
    await send_daily_joke()
    print(f"шутка запущена вручную {ctx.author.display_name}")



    # --- НОВАЯ ФУНКЦИЯ ДЛЯ ТЕРМИНАЛА ---
async def terminal_listener():
    """Асинхронно слушает терминал и отправляет сообщения в Discord, не блокируя бота."""
    await bot.wait_until_ready()
    # Небольшая задержка, чтобы текст вывелся после логов инициализации
    await asyncio.sleep(1)
    print("\n[Система]: Слушатель терминала запущен. Пишите сюда текст и жмите Enter для отправки:")

    while not bot.is_closed():
        try:
            # ainput() отдает управление боту, пока вы ничего не печатаете
            message_text = await aioconsole.ainput()

            if message_text.strip():
                channel = bot.get_channel(CONSOLE_CHANNEL_ID)
                if channel:
                    await channel.send(message_text)
                    print(f"[Успешно отправлено в Discord]: {message_text}")
                else:
                    print(f"[Ошибка]: Канал с ID {CONSOLE_CHANNEL_ID} не найден.")
        except Exception as e:
            print(f"[Ошибка терминала]: {e}")


# Функция, которая будет запускаться по расписанию
async def send_daily_joke():
    await bot.wait_until_ready()
    channel = bot.get_channel(JOKE_CHANNEL_ID)

    if channel is None:
        return

    if not os.path.exists(MEMES_FOLDER):
        print(f"Ошибка: Папка '{MEMES_FOLDER}' не найдена!")
        return

    valid_ext = (".png", ".jpg", ".jpeg", ".gif", ".webp")
    all_memes = [
        f for f in os.listdir(MEMES_FOLDER)
        if os.path.isfile(os.path.join(MEMES_FOLDER, f)) and f.lower().endswith(valid_ext)
    ]

    if not all_memes:
        print(f"В папке '{MEMES_FOLDER}' нет картинок!")
        return

    try:
        # Выбираем до 3 уникальных случайных картинок
        chosen_memes = random.sample(all_memes, k=min(3, len(all_memes)))
        discord_files = [discord.File(os.path.join(MEMES_FOLDER, name)) for name in chosen_memes]

        current_time = datetime.datetime.now().strftime("%H:%M")
        await channel.send(
            content=f"😂 **Минутка мемов по расписанию! Время: {current_time}**",
            files=discord_files
        )
    except Exception as e:
        print(f"Ошибка при автоматической отправке мемов: {e}")


@bot.event
async def on_ready():
    # Инициализация Базы Данных при запуске
    async with aiosqlite.connect(DB_NAME, timeout=20.0) as db:
        await db.execute("PRAGMA journal_mode=WAL;")
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS user_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                timestamp TEXT,
                message_content TEXT
            )
        """
        )
        await db.commit()

    print(f"Бот {bot.user} успешно запущен!")
    print("База данных успешно подключена и проверена.")

    # Запускаем планировщик задач сразу после готовности бота
    scheduler = AsyncIOScheduler()

    trigger = CronTrigger(hour="2, 13, 17, 20", minute=00)

    # Добавляем функцию в планировщик
    scheduler.add_job(send_daily_joke, trigger)
    scheduler.start()
    print("Планировщик задач успешно запущен (каждый день в 02, 13, 17, 20).")

    # Запускаем асинхронный фоновый процесс для терминала
    bot.loop.create_task(terminal_listener())


@bot.event
async def on_message(message, timeout=20.0):
    # Игнорируем сообщения от самого бота
    if message.author == bot.user:
        return

    user_text = message.content.lower().strip()
    msg_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ЗАПИСЬ СООБЩЕНИЯ В БАЗУ ДАННЫХ
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            INSERT INTO user_messages (user_id, username, timestamp, message_content)
            VALUES (?, ?, ?, ?)
        """,
            (message.author.id, message.author.name, msg_time, message.content),
        )
        await db.commit()

    # Исправлено: Правильная проверка запрещенных слов
    bad_words = ["иди нахуй", "еблан", "пидор", "хуесос", "ибанько"]
    if any(word in user_text for word in bad_words):
        await message.reply(
            "Опа! Щас тебе мут прилетит гадость ты такая @everyone "
        )
        return

    if user_text == "эй бот":
        await message.reply(
            "Я тут! Чего хотел? Используй `/ask [вопрос]`, если нужно что-то узнать. 😉"
        )
        return

    # Запуск команд (без этого /ask не будет работать)
    await bot.process_commands(message)


# Команда для общения с ИИ
@bot.command(name="ask")
async def ask_gemini(ctx, *, question: str):
    async with ctx.typing():
        try:
            config = types.GenerateContentConfig(
                system_instruction=(
                    "Ты помощник в Discord. Отвечай кратко, по делу и на русском языке. "
                    "СТРОГО ЗАПРЕЩЕНО использовать LaTeX, символы $, \\text, \\rightarrow и похожие теги. "
                    "Пиши формулы обычным текстом с подстрочными индексами (например: KMnO₄, H₂O₂, O₂, →, ↑) "
                    "и используй только стандартный Markdown Discord (жирный текст, списки)."
                )
            )
            chat = ai_client.chats.create(model="gemini-3.5-flash-lite", config=config)
            response = await chat.send_message(question)

            parts = split_text(response.text)
            for i, part in enumerate(parts):
                if i == 0:
                    await ctx.reply(part)
                else:
                    await ctx.send(part)
        except Exception as e:
            await ctx.send(f"Ошибка ИИ: {e}")


# Запуск бота
bot.run(TOKEN)
TOKEN = os.getenv("BOT_TOKEN")
AI_API_KEY = os.getenv("API_KEY")

current_time = datetime.datetime.now().strftime("%H:%M")

# Настройка Discord-бота
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents)

# Инициализируем клиент НАПРЯМУЮ
ai_client = genai.Client(api_key = AI_API_KEY).aio

# ID каналов
JOKE_CHANNEL_ID = 1409242944069701672 # мемасики
CONSOLE_CHANNEL_ID = 1409238450347048962  # ид для вывода текста в канал (админка 1423637239706947584) (общалка основ 1409238450347048962)

DB_NAME = "bot_history.db"  # Название файла базы данных

PATH_TO_FOLDER = "./boykisserphoto"

boykisserlinks = [
    "https://wimg.rule34.xxx/thumbnails/6816/thumbnail_38e574a93d3165068a85e52e1ba00710.jpg?7780289",
    "https://wimg.rule34.xxx/thumbnails/4867/thumbnail_03cace13f9605fa4a2a080dcffd734da5100a2b5.jpg?9502817",
    "https://wimg.rule34.xxx/thumbnails/4432/thumbnail_b221f3e5445f586c8ff1c225161c2647.jpg?9226069",
    "https://wimg.rule34.xxx/thumbnails/3680/thumbnail_0aef0f04e26d929a4768b32aa0528f08.jpg?10625790",
    "https://wimg.rule34.xxx/thumbnails/465/thumbnail_d47ea7c10f4e2cd722a5de06ae80ce25.jpg?18538654",
    "https://wimg.rule34.xxx/thumbnails/2552/thumbnail_c9a1123666dc2ff4c3c5a5285b6ceb86.jpg?18645828",
    "https://wimg.rule34.xxx/thumbnails/3626/thumbnail_f6af1b7557d8c7cfdf1d3552da95b7ae.jpg?16978136",
    "https://wimg.rule34.xxx/thumbnails/1388/thumbnail_1a37117b409682f6aa40e36e036ab6c8.jpg?16028349",
    "https://wimg.rule34.xxx/thumbnails/4696/thumbnail_826fd1626d80b5f0645b7f4cf70f7ec9.jpg?15617142",
    "https://wimg.rule34.xxx/thumbnails/3678/thumbnail_d6f87cb57b29ee85b78ef4559aa6baac.jpg?13002534",
    "https://wimg.rule34.xxx/thumbnails/2666/thumbnail_e90d4f8b1e3f76fdcd0d49c1b1ec54c1.jpg?11410696",
    "https://wimg.rule34.xxx//images/1237/e80f30464be58e61bb0f36355ed12be6.jpeg?11148991",
    "https://wimg.rule34.xxx/thumbnails/1818/thumbnail_4d912da4d134b92860605eba4a06ee7f.jpg?10078159",
    "https://wimg.rule34.xxx//samples/4867/sample_03cace13f9605fa4a2a080dcffd734da5100a2b5.jpg?9502817",
    "https://wimg.rule34.xxx/thumbnails/6807/thumbnail_e69089d57af61f8ca35eaf545ee7bc8a.jpg?7771057",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSL9VY0a9_SpWZ0v7MogKc4T9olPmAmOMiykLJoAf8-mA&s=10",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQgxwRIfkgLnQUHPVYWX8eQLCkH2QkD9cRqxO-NNZf8fA&s=10",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQbxWXp5Lld7hTmiuc9Wc1L2hm5b7QSF7uazQoAnmKYlg&s=10",
    "https://wimg.rule34.xxx//images/1848/a01d8d0a9fa52bb0df210a4b4a3901c4.jpeg?11473629"
]


@bot.command(name="boykisserlinks")
async def furrysend(ctx, amount: int = 1):
    # 1. Проверка на отрицательные числа или ноль
    if amount <= 0:
        await ctx.send("ахахахха продод как можно вводить 0 и меньше")
        return

    # 2. Защита сервера: ограничиваем максимальное количество до 20
    if amount > 20:
        await ctx.send("Ах ты проказник хотел сломать сервер фурятинкой? 20 макс")
        return

    # 3. Выбираем нужное количество случайных URL из вашего списка
    random_urls = random.choices(boykisserlinks, k=amount)

    for url in random_urls:
        # Оборачиваем в <>, чтобы скрыть текст ссылки и показать только картинку
        await ctx.send(f"<{url}>")



@bot.command(name="boykisser")
async def furrysend(ctx, amount: int = 1):
    # 1. Проверка на отрицательные числа или ноль
    if amount <= 0:
        await ctx.send("ахахахха продод как можно вводить 0 и меньше")
        return

    # 2. Защита сервера: ограничиваем максимальное количество до 20
    if amount > 50:
        await ctx.send("Ах ты проказник хотел сломать сервер фурятинкой? 50 макс")
        return

    # Проверяем, существует ли папка и есть ли в ней файлы
    if not os.path.exists(PATH_TO_FOLDER):
        await ctx.send("Ошибка: Папка с картинками не найдена на сервере!")
        return

    # Получаем список всех файлов в папке (картинки)
    all_images = [f for f in os.listdir(PATH_TO_FOLDER) if os.path.isfile(os.path.join(PATH_TO_FOLDER, f))]

    if not all_images:
        await ctx.send("В папке пока нет картинок :(")
        return

    # Корректируем k, если в папке картинок меньше, чем запросил пользователь
    # random.choices может дублировать файлы. Если хотите БЕЗ повторов, замените random.choices на random.sample
    actual_amount = min(amount, len(all_images))
    random_images = random.choices(all_images, k=actual_amount)

    # 3. Отправляем файлы в чат
    for img_name in random_images:
        img_path = os.path.join(PATH_TO_FOLDER, img_name)

        # Открываем файл и оборачиваем его в объект discord.File
        with open(img_path, 'rb') as f:
            picture = discord.File(f)
            await ctx.send(file=picture)


    # --- НОВАЯ ФУНКЦИЯ ДЛЯ ТЕРМИНАЛА ---
async def terminal_listener():
    """Асинхронно слушает терминал и отправляет сообщения в Discord, не блокируя бота."""
    await bot.wait_until_ready()
    # Небольшая задержка, чтобы текст вывелся после логов инициализации
    await asyncio.sleep(1)
    print("\n[Система]: Слушатель терминала запущен. Пишите сюда текст и жмите Enter для отправки:")

    while not bot.is_closed():
        try:
            # ainput() отдает управление боту, пока вы ничего не печатаете
            message_text = await aioconsole.ainput()

            if message_text.strip():
                channel = bot.get_channel(CONSOLE_CHANNEL_ID)
                if channel:
                    await channel.send(message_text)
                    print(f"[Успешно отправлено в Discord]: {message_text}")
                else:
                    print(f"[Ошибка]: Канал с ID {CONSOLE_CHANNEL_ID} не найден.")
        except Exception as e:
            print(f"[Ошибка терминала]: {e}")


# Функция, которая будет запускаться по расписанию
async def send_daily_joke():
    await bot.wait_until_ready()
    channel = bot.get_channel(JOKE_CHANNEL_ID)

    if channel is None:
        return

    # Список разных промптов
    prompts = [
        "Расскажи короткую шутку про программистов или технологии.",
        "Расскажи смешной короткий анекдот с неожиданной концовкой.",
        "Расскажи ироничную шутку про повседневную жизнь, работу или быт.",
        "Напиши одну случайную, очень короткую и абсурдную шутку.",
        "Напиши короткую и жизненную шутку про отношения или современные тренды.",
        "Напиши короткую шутку про милых фембойчиков.",
        "Напиши шутку про тупость Антония.",
        "Напиши короткую шутку про милых фурри.",
    ]

    # Бот каждый раз будет случайно выбирать один из вариантов
    random_prompt = random.choice(prompts)

    try:
        chat = ai_client.chats.create(model="gemini-3.5-flash-lite")
        response = await chat.send_message(random_prompt)

        current_time = datetime.datetime.now().strftime("%H:%M")
        await channel.send(
            f"🤖 **Минутка юмора по расписанию! Время: {current_time}**\n\n{response.text[:1900]}"
        )
    except Exception as e:
        print(f"Ошибка при автоматической генерации шутки: {e}")


@bot.event
async def on_ready():
    # Инициализация Базы Данных при запуске
    async with aiosqlite.connect(DB_NAME, timeout=20.0) as db:
        await db.execute("PRAGMA journal_mode=WAL;")
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS user_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                timestamp TEXT,
                message_content TEXT
            )
        """
        )
        await db.commit()

    print(f"Бот {bot.user} успешно запущен!")
    print("База данных успешно подключена и проверена.")

    # Запускаем планировщик задач сразу после готовности бота
    scheduler = AsyncIOScheduler()

    trigger = CronTrigger(hour="2, 17, 19, 20, 21, 22", minute=0)

    # Добавляем функцию в планировщик
    scheduler.add_job(send_daily_joke, trigger)
    scheduler.start()
    print("Планировщик задач успешно запущен (каждый день в 02, 17, 19, 20, 21, 22).")

    # Запускаем асинхронный фоновый процесс для терминала
    bot.loop.create_task(terminal_listener())


@bot.event
async def on_message(message, timeout=20.0):
    # Игнорируем сообщения от самого бота
    if message.author == bot.user:
        return

    user_text = message.content.lower().strip()
    msg_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ЗАПИСЬ СООБЩЕНИЯ В БАЗУ ДАННЫХ
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            INSERT INTO user_messages (user_id, username, timestamp, message_content)
            VALUES (?, ?, ?, ?)
        """,
            (message.author.id, message.author.name, msg_time, message.content),
        )
        await db.commit()

    # Исправлено: Правильная проверка запрещенных слов
    bad_words = ["иди нахуй", "еблан", "пидор", "хуесос", "ибанько"]
    if any(word in user_text for word in bad_words):
        await message.reply(
            "Опа! Щас тебе мут прилетит гадость ты такая @everyone "
        )
        return

    if user_text == "эй бот":
        await message.reply(
            "Я тут! Чего хотел? Используй `/ask [вопрос]`, если нужно что-то узнать. 😉"
        )
        return

    # Запуск команд (без этого /ask не будет работать)
    await bot.process_commands(message)


# Команда для общения с ИИ
@bot.command(name="ask")
async def ask_gemini(ctx, *, question: str):
    async with ctx.typing():
        try:
            chat = ai_client.chats.create(model="gemini-3.5-flash-lite")
            response = await chat.send_message(question)
            await ctx.reply(response.text[:2000])
        except Exception as e:
            await ctx.send(f"Ошибка ИИ: {e}")


# Запуск бота
bot.run(TOKEN)

import logging
import os
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("BOT_TOKEN", "8724742403:AAEY8II2vGhgN43ctHasYu144hhxXKZ066w")
ADMIN_USERNAME = "ibrohim_davronbekovich"

TASKS = [
    # Уровень 1
    {"num":1,  "level":"Уровень 1 — Фото",    "emoji":"🎨", "title":"Искусство в классе",     "text":"🎨 *Задание 1 — Искусство в классе*\n\nНайдите в классе учителя, который сможет подсказать вам, где находятся интересные факты о школе.\n\n📸 Сфотографируйтесь с этим учителем и отправьте фото сюда!"},
    {"num":2,  "level":"Уровень 1 — Фото",    "emoji":"🌸", "title":"Цветы на дворе",          "text":"🌸 *Задание 2 — Цветы на дворе*\n\nНайдите самый яркий цветок на дворе и сделайте с ним групповое фото.\n\n📸 Отправьте фото сюда!"},
    {"num":3,  "level":"Уровень 1 — Фото",    "emoji":"🎈", "title":"Воздушные шары",          "text":"🎈 *Задание 3 — Воздушные шары*\n\nСфотографируйтесь с воздушным шаром или чем-то круглым.\n\n📸 Отправьте фото сюда!"},
    {"num":4,  "level":"Уровень 1 — Фото",    "emoji":"👣", "title":"Сосчитай шаги",           "text":"👣 *Задание 4 — Сосчитай шаги*\n\nПройдите от входа в школу до лестницы и посчитайте шаги.\n\n📸 Сфотографируйтесь у лестницы и напишите количество шагов!"},
    {"num":5,  "level":"Уровень 1 — Фото",    "emoji":"✂️", "title":"Детское творчество",      "text":"✂️ *Задание 5 — Детское творчество*\n\nСоздайте из подручных материалов маленькое искусство — оригами или рисунок.\n\n📸 Сфотографируйте творение и отправьте сюда!"},
    {"num":6,  "level":"Уровень 1 — Фото",    "emoji":"✍️", "title":"Письмо-подсказка",        "text":"✍️ *Задание 6 — Письмо-подсказка*\n\nНайдите самого креативного учителя и попросите его написать вам короткое стихотворение.\n\n📸 Сфотографируйте стихотворение и отправьте сюда!"},
    {"num":7,  "level":"Уровень 1 — Фото",    "emoji":"🔍", "title":"Секретный знак",          "text":"🔍 *Задание 7 — Секретный знак*\n\nНайдите на стенах школы любой знак (знак безопасности, указатель) и сфотографируйте его.\n\n📸 Отправьте фото сюда!"},
    # Уровень 2
    {"num":8,  "level":"Уровень 2 — Ролики",  "emoji":"🎤", "title":"Командная викторина",     "text":"🎤 *Задание 8 — Командная викторина*\n\nПридумайте с друзьями три вопроса о школе и запишите их на видео.\n\n🎥 Отправьте видео или фото с вопросами сюда!"},
    {"num":9,  "level":"Уровень 2 — Ролики",  "emoji":"⚽", "title":"Спорт в действии",       "text":"⚽ *Задание 9 — Спорт в действии*\n\nСоздайте мини-выступление по какому-либо виду спорта (футбол, волейбол).\n\n🎥 Запишите видео или сделайте фото и отправьте сюда!"},
    {"num":10, "level":"Уровень 2 — Ролики",  "emoji":"🤸", "title":"Необычная поза",          "text":"🤸 *Задание 10 — Необычная поза*\n\nКаждому участнику нужно придумать свою уникальную позу для фото на фоне школы.\n\n📸 Отправьте общее фото всех поз сюда!"},
    {"num":11, "level":"Уровень 2 — Ролики",  "emoji":"🧩", "title":"Загадочная игра",         "text":"🧩 *Задание 11 — Загадочная игра*\n\nНапишите загадку о каком-либо предмете в школе.\n\n📸 Сфотографируйте загадку и отправьте сюда!"},
    {"num":12, "level":"Уровень 2 — Ролики",  "emoji":"🏫", "title":"Променад по этажам",      "text":"🏫 *Задание 12 — Променад по этажам*\n\nИсследуйте все 5 этажей и найдите интересный факт о каждом.\n\n📸 Сфотографируйте факты (записанные на бумаге) и отправьте сюда!"},
    {"num":13, "level":"Уровень 2 — Ролики",  "emoji":"📚", "title":"Чтение вслух",            "text":"📚 *Задание 13 — Чтение вслух*\n\nНайдите книгу в библиотеке и прочитайте отрывок вслух.\n\n🎥 Запишите видео или сфотографируйтесь с книгой и отправьте сюда!"},
    # Уровень 3
    {"num":14, "level":"Уровень 3 — Сложные", "emoji":"🗺️", "title":"Карта сокровищ",         "text":"🗺️ *Задание 14 — Карта сокровищ*\n\nСоздайте карту, на которой отметите самые интересные места в школе.\n\n📸 Сфотографируйте карту и отправьте сюда!"},
    {"num":15, "level":"Уровень 3 — Сложные", "emoji":"🪪", "title":"Визитка команды",         "text":"🪪 *Задание 15 — Визитка команды*\n\nСделайте креативную визитку своей команды с её названием и участниками.\n\n📸 Сфотографируйте визитку и отправьте сюда!"},
    {"num":16, "level":"Уровень 3 — Сложные", "emoji":"♻️", "title":"Экологическая миссия",   "text":"♻️ *Задание 16 — Экологическая миссия*\n\nСоберите мусор на территории двора и зафиксируйте его количество на фото.\n\n📸 Отправьте фото сюда!"},
    {"num":17, "level":"Уровень 3 — Сложные", "emoji":"🎭", "title":"Творческое задание",      "text":"🎭 *Задание 17 — Творческое задание*\n\nСоставьте короткую сценку о жизни в школе и покажите её всем участникам квеста.\n\n🎥 Запишите видео сценки и отправьте сюда!"},
    {"num":18, "level":"Уровень 3 — Сложные", "emoji":"🏆", "title":"Финишный аккорд",        "text":"🏆 *Задание 18 — Финишный аккорд*\n\nСоздайте коллективную фотографию всей команды на фоне школы!\n\n📸 Отправьте финальное фото — это последнее задание!"},
]

WAITING_TEAM = 1
WAITING_PHOTO = 2


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    args = context.args

    task_index = None
    if args and args[0].startswith("task"):
        try:
            task_index = int(args[0].replace("task", "")) - 1
            if task_index < 0 or task_index >= len(TASKS):
                task_index = None
        except ValueError:
            task_index = None

    context.user_data["name"] = user.first_name or "Участник"
    context.user_data["pending_task"] = task_index

    if "team" in context.user_data:
        if task_index is not None:
            context.user_data["step"] = task_index
            await send_task(update, context, task_index)
        else:
            await update.message.reply_text("🔍 Найдите QR-код задания и сканируйте его!")
        return WAITING_PHOTO

    if task_index is not None:
        task = TASKS[task_index]
        intro = (
            f"👋 Привет, *{user.first_name}*! Добро пожаловать в школьный квест!\n\n"
            f"Ты нашёл карточку: {task['emoji']} *{task['title']}*\n"
            f"_{task['level']}_\n\n"
            "Сначала напиши название своей команды 👇"
        )
    else:
        intro = (
            f"👋 Привет, *{user.first_name}*! Добро пожаловать в школьный квест!\n\n"
            "🏫 Найдите QR-коды по всей школе и выполняйте задания!\n\n"
            "Напиши название своей команды 👇"
        )

    await update.message.reply_text(intro, parse_mode="Markdown")
    return WAITING_TEAM


async def handle_team(update: Update, context: ContextTypes.DEFAULT_TYPE):
    team = update.message.text.strip()
    context.user_data["team"] = team
    context.user_data["completed"] = []

    await update.message.reply_text(
        f"✅ Команда *{team}* зарегистрирована! Удачи! 🚀",
        parse_mode="Markdown"
    )

    task_index = context.user_data.get("pending_task")
    if task_index is not None:
        context.user_data["step"] = task_index
        await send_task(update, context, task_index)
    else:
        await update.message.reply_text("🔍 Найдите первый QR-код и сканируйте его!")

    return WAITING_PHOTO


async def send_task(update: Update, context: ContextTypes.DEFAULT_TYPE, index: int):
    task = TASKS[index]
    context.user_data["step"] = index
    header = f"_{task['level']}_\n\n"
    await update.message.reply_text(header + task["text"], parse_mode="Markdown")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")
    team = context.user_data.get("team", "Неизвестная команда")
    name = context.user_data.get("name", "Участник")
    user = update.effective_user

    if step is None:
        await update.message.reply_text("🔍 Сначала найди QR-код задания и сканируй его!")
        return WAITING_PHOTO

    task = TASKS[step]
    completed = context.user_data.get("completed", [])
    if step not in completed:
        completed.append(step)
    context.user_data["completed"] = completed

    caption = (
        f"{task['level']}\n"
        f"📸 Задание {task['num']}: {task['emoji']} {task['title']}\n"
        f"👤 {name} (@{user.username or 'без username'})\n"
        f"👥 Команда: {team}\n"
        f"✅ Выполнено: {len(completed)}/18"
    )

    try:
        photo = update.message.photo[-1]
        await context.bot.send_photo(
            chat_id=f"@{ADMIN_USERNAME}",
            photo=photo.file_id,
            caption=caption
        )
    except Exception as e:
        logger.warning(f"Admin forward error: {e}")

    if len(completed) >= len(TASKS):
        await update.message.reply_text(
            "🎉 *ПОЗДРАВЛЯЕМ!*\n\n"
            f"Команда *{team}* прошла весь квест!\n\n"
            "✅ Все 18 заданий выполнены!\n"
            "Покажите организаторам этот экран — вы победители! 🏆",
            parse_mode="Markdown"
        )
    else:
        remaining = len(TASKS) - len(completed)
        await update.message.reply_text(
            f"✅ *Задание {task['num']} выполнено!* {task['emoji']}\n\n"
            f"Выполнено: {len(completed)}/18 • Осталось: {remaining}\n\n"
            "🔍 Ищите следующий QR-код по школе!",
            parse_mode="Markdown"
        )

    return WAITING_PHOTO


async def handle_text_waiting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")
    # Task 4 (index 3) accepts text answer for step count
    if step == 3:
        team = context.user_data.get("team", "Неизвестная команда")
        name = context.user_data.get("name", "Участник")
        user = update.effective_user
        completed = context.user_data.get("completed", [])
        if step not in completed:
            completed.append(step)
        context.user_data["completed"] = completed
        try:
            await context.bot.send_message(
                chat_id=f"@{ADMIN_USERNAME}",
                text=(
                    f"Уровень 1 — Фото\n"
                    f"👣 Задание 4: Сосчитай шаги\n"
                    f"👤 {name} (@{user.username or 'без username'})\n"
                    f"👥 Команда: {team}\n"
                    f"📝 Ответ: {update.message.text}\n"
                    f"✅ Выполнено: {len(completed)}/18"
                )
            )
        except Exception as e:
            logger.warning(f"Admin text forward error: {e}")
        await update.message.reply_text(
            f"✅ *Задание 4 выполнено!* 👣\n\nВыполнено: {len(completed)}/18\n\n🔍 Ищите следующий QR-код!",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("📸 Отправь фото или видео для выполнения задания!")
    return WAITING_PHOTO


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    team = context.user_data.get("team", "не указана")
    completed = context.user_data.get("completed", [])
    done_nums = sorted([TASKS[i]["num"] for i in completed])
    remaining = 18 - len(completed)

    if len(completed) >= 18:
        text = f"🏆 Команда *{team}* завершила квест! Все 18 заданий выполнены!"
    else:
        done_str = ", ".join([f"#{n}" for n in done_nums]) or "нет"
        text = (
            f"📊 Команда: *{team}*\n"
            f"✅ Выполнено: {len(completed)}/18\n"
            f"✔️ Задания: {done_str}\n"
            f"⏳ Осталось: {remaining}"
        )
    await update.message.reply_text(text, parse_mode="Markdown")


def main():
    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            WAITING_TEAM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_team),
            ],
            WAITING_PHOTO: [
                MessageHandler(filters.PHOTO | filters.VIDEO, handle_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_waiting),
                CommandHandler("status", status),
                CommandHandler("start", start),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
        allow_reentry=True,
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("status", status))

    logger.info("Bot started! @quest_ihl_bot — 18 tasks")
    app.run_polling()


if __name__ == "__main__":
    main()

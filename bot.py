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
    {
        "num": 1,
        "emoji": "🎨",
        "title": "Искусство в классе",
        "text": (
            "🎨 *Задание 1 — Искусство в классе*\n\n"
            "Найдите в классе учителя, который сможет подсказать вам, "
            "где находятся интересные факты о школе.\n\n"
            "📸 Сфотографируйтесь с этим учителем и отправьте фото сюда!"
        ),
    },
    {
        "num": 2,
        "emoji": "🌸",
        "title": "Цветы на дворе",
        "text": (
            "🌸 *Задание 2 — Цветы на дворе*\n\n"
            "Найдите самый яркий цветок на дворе и сделайте с ним групповое фото.\n\n"
            "📸 Отправьте групповое фото с цветком сюда!"
        ),
    },
    {
        "num": 3,
        "emoji": "🎈",
        "title": "Воздушные шары",
        "text": (
            "🎈 *Задание 3 — Воздушные шары*\n\n"
            "Сфотографируйтесь с воздушным шаром или чем-то круглым.\n\n"
            "📸 Отправьте фото с круглым предметом сюда!"
        ),
    },
    {
        "num": 4,
        "emoji": "👣",
        "title": "Сосчитай шаги",
        "text": (
            "👣 *Задание 4 — Сосчитай шаги*\n\n"
            "Пройдите от входа в школу до лестницы и посчитайте шаги.\n\n"
            "📸 Сфотографируйтесь у лестницы и напишите, сколько шагов насчитали!"
        ),
    },
    {
        "num": 5,
        "emoji": "✂️",
        "title": "Детское творчество",
        "text": (
            "✂️ *Задание 5 — Детское творчество*\n\n"
            "Создайте из подручных материалов маленькое искусство — оригами или рисунок.\n\n"
            "📸 Сфотографируйте своё творение и отправьте сюда!"
        ),
    },
    {
        "num": 6,
        "emoji": "✍️",
        "title": "Письмо-подсказка",
        "text": (
            "✍️ *Задание 6 — Письмо-подсказка*\n\n"
            "Найдите самого креативного учителя и попросите его написать вам короткое стихотворение.\n\n"
            "📸 Сфотографируйте стихотворение и отправьте сюда!"
        ),
    },
    {
        "num": 7,
        "emoji": "🔍",
        "title": "Секретный знак",
        "text": (
            "🔍 *Задание 7 — Секретный знак*\n\n"
            "Найдите на стенах школы любой знак (знак безопасности, указатель) и сфотографируйте его.\n\n"
            "📸 Отправьте фото знака сюда — это последнее задание!"
        ),
    },
]

WAITING_TEAM = 1
WAITING_PHOTO = 2


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Called when user scans QR: t.me/quest_ihl_bot?start=task1 (1-indexed)"""
    user = update.effective_user
    args = context.args  # e.g. ["task3"]

    # Parse which task was scanned
    task_index = None
    if args and args[0].startswith("task"):
        try:
            task_index = int(args[0].replace("task", "")) - 1
            if task_index < 0 or task_index >= len(TASKS):
                task_index = None
        except ValueError:
            task_index = None

    context.user_data["name"] = user.first_name or "Участник"
    context.user_data["pending_task"] = task_index  # save which task to show after team entry

    # If team already set, go straight to task
    if "team" in context.user_data:
        if task_index is not None:
            context.user_data["step"] = task_index
            await send_task(update, context, task_index)
            return WAITING_PHOTO
        else:
            await send_task(update, context, context.user_data.get("step", 0))
            return WAITING_PHOTO

    # Ask for team name first
    if task_index is not None:
        task = TASKS[task_index]
        intro = (
            f"👋 Привет, *{user.first_name}*! Добро пожаловать в школьный квест!\n\n"
            f"Ты нашёл карточку: {task['emoji']} *{task['title']}*\n\n"
            "Сначала напиши название своей команды 👇"
        )
    else:
        intro = (
            f"👋 Привет, *{user.first_name}*! Добро пожаловать в школьный квест!\n\n"
            "🏫 Найдите QR-коды по всей школе и выполняйте задания!\n\n"
            "Сначала напиши название своей команды 👇"
        )

    await update.message.reply_text(intro, parse_mode="Markdown")
    return WAITING_TEAM


async def handle_team(update: Update, context: ContextTypes.DEFAULT_TYPE):
    team = update.message.text.strip()
    context.user_data["team"] = team
    context.user_data["completed"] = []

    task_index = context.user_data.get("pending_task")

    await update.message.reply_text(
        f"✅ Команда *{team}* зарегистрирована! Удачи! 🚀",
        parse_mode="Markdown"
    )

    if task_index is not None:
        context.user_data["step"] = task_index
        await send_task(update, context, task_index)
    else:
        await update.message.reply_text(
            "Найдите первый QR-код и сканируйте его! 🔍"
        )

    return WAITING_PHOTO


async def send_task(update: Update, context: ContextTypes.DEFAULT_TYPE, index: int):
    task = TASKS[index]
    context.user_data["step"] = index
    await update.message.reply_text(task["text"], parse_mode="Markdown")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")
    team = context.user_data.get("team", "Неизвестная команда")
    name = context.user_data.get("name", "Участник")
    user = update.effective_user

    if step is None:
        await update.message.reply_text(
            "Сначала найди QR-код задания и сканируй его! 🔍"
        )
        return WAITING_PHOTO

    task = TASKS[step]

    # Track completed tasks
    completed = context.user_data.get("completed", [])
    if step not in completed:
        completed.append(step)
    context.user_data["completed"] = completed

    # Forward photo to admin
    caption = (
        f"📸 Задание {task['num']}: {task['emoji']} {task['title']}\n"
        f"👤 {name} (@{user.username or 'без username'})\n"
        f"👥 Команда: {team}\n"
        f"✅ Выполнено заданий: {len(completed)}/7"
    )

    try:
        photo = update.message.photo[-1]
        await context.bot.send_photo(
            chat_id=f"@{ADMIN_USERNAME}",
            photo=photo.file_id,
            caption=caption
        )
    except Exception as e:
        logger.warning(f"Could not forward to admin: {e}")

    if len(completed) >= len(TASKS):
        await update.message.reply_text(
            "🎉 *ПОЗДРАВЛЯЕМ!*\n\n"
            f"Команда *{team}* прошла весь квест!\n\n"
            "✅ Все 7 заданий выполнены!\n"
            "Покажите организаторам этот экран — вы победители! 🏆",
            parse_mode="Markdown"
        )
    else:
        remaining = len(TASKS) - len(completed)
        await update.message.reply_text(
            f"✅ *Задание {task['num']} выполнено!* {task['emoji']}\n\n"
            f"Выполнено: {len(completed)}/7\n"
            f"Осталось найти QR-кодов: {remaining}\n\n"
            "🔍 Ищите следующий QR-код по школе!",
            parse_mode="Markdown"
        )

    return WAITING_PHOTO


async def handle_text_in_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text when waiting for photo — might be step count for task 4"""
    step = context.user_data.get("step")
    if step == 3:  # Task 4 — count steps
        text = update.message.text
        team = context.user_data.get("team", "Неизвестная команда")
        name = context.user_data.get("name", "Участник")
        user = update.effective_user

        completed = context.user_data.get("completed", [])
        if step not in completed:
            completed.append(step)
        context.user_data["completed"] = completed

        await context.bot.send_message(
            chat_id=f"@{ADMIN_USERNAME}",
            text=(
                f"👣 Задание 4: Сосчитай шаги\n"
                f"👤 {name} (@{user.username or 'без username'})\n"
                f"👥 Команда: {team}\n"
                f"📝 Ответ: {text}\n"
                f"✅ Выполнено: {len(completed)}/7"
            )
        )

        remaining = len(TASKS) - len(completed)
        await update.message.reply_text(
            f"✅ *Задание 4 выполнено!* 👣\n\n"
            f"Выполнено: {len(completed)}/7\n"
            f"🔍 Ищите следующий QR-код по школе!",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("📸 Отправь фото для выполнения задания!")

    return WAITING_PHOTO


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    team = context.user_data.get("team", "не указана")
    completed = context.user_data.get("completed", [])
    done_nums = sorted([TASKS[i]["num"] for i in completed])
    all_nums = [t["num"] for t in TASKS]
    remaining = [n for n in all_nums if n not in done_nums]

    if len(completed) >= len(TASKS):
        text = f"🏆 Команда *{team}* завершила весь квест! Все 7 заданий выполнены!"
    else:
        done_str = ", ".join([f"#{n}" for n in done_nums]) or "нет"
        left_str = ", ".join([f"#{n}" for n in remaining])
        text = (
            f"📊 Команда: *{team}*\n"
            f"✅ Выполнено: {len(completed)}/7\n"
            f"✔️ Задания: {done_str}\n"
            f"⏳ Осталось: {left_str}"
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
                MessageHandler(filters.PHOTO, handle_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_in_photo),
                CommandHandler("status", status),
                CommandHandler("start", start),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
        allow_reentry=True,
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("status", status))

    logger.info("Bot started! @quest_ihl_bot")
    app.run_polling()


if __name__ == "__main__":
    main()

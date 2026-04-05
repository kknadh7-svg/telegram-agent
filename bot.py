import os
import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

from tools.web_search import web_search
from tools.image_engine import generate_image
from tools.calendar_tool import get_events, create_event, delete_event


# ==============================
# 🔊 VOICE FUNCTION (MAC)
# ==============================
def speak(text):
    try:
        clean_text = text.replace('"', '')
        os.system(f'say "{clean_text}"')
    except:
        pass


# ==============================
# 🧠 MEMORY SYSTEM
# ==============================
MEMORY_FILE = "memory.txt"


def load_tasks():
    if not os.path.exists(MEMORY_FILE):
        return []

    with open(MEMORY_FILE, "r") as f:
        return [t.strip() for t in f.readlines() if t.strip()]


def save_tasks(tasks):
    with open(MEMORY_FILE, "w") as f:
        for t in tasks:
            f.write(t + "\n")


def add_task(task):
    tasks = load_tasks()
    tasks.append(task)
    save_tasks(tasks)
    return "✅ Task added"


def delete_task(task):
    tasks = load_tasks()
    tasks = [t for t in tasks if task.lower() not in t.lower()]
    save_tasks(tasks)
    return "🗑️ Task removed"


def list_tasks():
    tasks = load_tasks()

    if not tasks:
        return "📭 No tasks"

    output = "📝 Your Tasks:\n\n"
    for i, t in enumerate(tasks, 1):
        output += f"{i}. {t}\n"

    return output


# ==============================
# 📅 DATE HELPERS
# ==============================
def get_today():
    return datetime.date.today().strftime("%B %d, %Y")


def get_date_from_text(text):
    today = datetime.date.today()
    if "tomorrow" in text:
        return today + datetime.timedelta(days=1)
    return today


# ==============================
# 🧠 MAIN AGENT
# ==============================
def run_agent(user_input):
    text = user_input.lower()

    # 📅 DATE
    if "date" in text:
        return f"📅 {get_today()}"

    # 📝 ADD TASK
    elif "i need to" in text or "remind me" in text:
        return add_task(user_input)

    # 🗑️ DELETE TASK / EVENT (SMART)
    elif "remove" in text or "delete" in text:

        # 👉 If event related
        if any(word in text for word in ["meeting", "event", "call"]):
            return delete_event(user_input)

        task = (
            text.replace("remove", "")
            .replace("delete", "")
            .replace("task", "")
            .replace("reminder", "")
            .strip()
        )
        return delete_task(task)

    # 📋 LIST TASKS
    elif "my tasks" in text:
        return list_tasks()

    # 📅 VIEW EVENTS
    elif any(word in text for word in ["schedule", "events", "calendar"]) and "what" in text:
        date = get_date_from_text(text)
        return get_events(date)

    # 📅 CREATE EVENT (SMART NLP)
    elif any(word in text for word in ["schedule", "meeting", "call", "book", "appointment"]):
        return create_event(user_input)

    # 🌍 NEWS
    elif "news" in text:
        return web_search(user_input + " latest")

    # 🎨 IMAGE
    elif "image" in text or "generate" in text:
        return generate_image(user_input)

    return "I can help with tasks, schedule, news, images, reminders."


# ==============================
# 🤖 TELEGRAM HANDLER
# ==============================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_input = update.message.text
        result = run_agent(user_input)

        if not result:
            result = "⚠️ No response"

        # 🔊 VOICE CONTROL
        if "speak" in user_input.lower() or "voice" in user_input.lower():
            speak(result)

        # 📸 IMAGE
        if isinstance(result, str) and result.endswith(".png"):
            await update.message.reply_photo(photo=open(result, "rb"))
        else:
            await update.message.reply_text(result)

    except Exception as e:
        print("ERROR:", e)
        await update.message.reply_text("⚠️ Something went wrong")


# ==============================
# 🚀 MAIN
# ==============================
if __name__ == "__main__":
    TOKEN = "8754336335:AAHExF40FhUh4-IIZhDuP7dRpf6oG_x-vfg"

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Agent Running with Voice...")
    app.run_polling()

# run.py - Single process to run both Flask and Telegram bot (Credits: Serena)
import threading
import time
from flask import Flask
from main import bot
import asyncio

app = Flask(__name__)

@app.route('/')
def home():
    return "Serena Bot is running!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def run_bot():
    # Pyrogram's run() is blocking; we call it in main thread or separate thread
    bot.run()

if __name__ == "__main__":
    # Run Flask in a daemon thread
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # Run bot in main thread (blocking)
    run_bot()

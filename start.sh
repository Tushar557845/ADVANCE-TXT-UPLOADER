#!/bin/bash
# Start Flask web server in background
gunicorn app:app --bind 0.0.0.0:8080 &
# Start Telegram bot in foreground (so container stays alive)
python3 main.py

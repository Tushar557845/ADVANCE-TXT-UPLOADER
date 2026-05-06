# Credit: Serena
import time
import math
from pyrogram.errors import FloodWait

class Timer:
    def __init__(self, time_between=5):
        self.start_time = time.time()
        self.time_between = time_between

    def can_send(self):
        if time.time() > (self.start_time + self.time_between):
            self.start_time = time.time()
            return True
        return False

timer = Timer()

def hrb(value, digits=2, delim="", postfix=""):
    if value is None:
        return None
    chosen_unit = "B"
    for unit in ("KiB", "MiB", "GiB", "TiB"):
        if value > 1000:
            value /= 1024
            chosen_unit = unit
        else:
            break
    return f"{value:.{digits}f}" + delim + chosen_unit + postfix

def hrt(seconds, precision=0):
    pieces = []
    value = seconds
    if value >= 86400:
        days = int(value / 86400)
        pieces.append(f"{days}d")
        value %= 86400
    if value >= 3600:
        hours = int(value / 3600)
        pieces.append(f"{hours}h")
        value %= 3600
    if value >= 60:
        minutes = int(value / 60)
        pieces.append(f"{minutes}m")
        value %= 60
    if value > 0 or not pieces:
        pieces.append(f"{int(value)}s")
    if not precision:
        return "".join(pieces)
    return "".join(pieces[:precision])

async def progress_bar(current, total, reply, start):
    if timer.can_send():
        now = time.time()
        diff = now - start
        if diff < 1:
            return
        perc = f"{current * 100 / total:.1f}%"
        elapsed = round(diff)
        speed = current / elapsed if elapsed > 0 else 0
        remaining = total - current
        eta = hrt(remaining / speed, 1) if speed > 0 else "-"
        sp = hrb(speed) + "/s"
        tot = hrb(total)
        cur = hrb(current)
        bar_length = 11
        filled = int(current * bar_length / total)
        bar = "🟢" * filled + "🔴" * (bar_length - filled)
        try:
            await reply.edit(
                f"</b>╭──⌯════🌟UPLOADING🌟═════⌯──╮\n├⚡ {bar}\n"
                f"├🚀 Speed ➠ {sp}\n├📛 Progress ➠ {perc}\n"
                f"├📟 Loaded ➠ {cur}\n├🧲 Size ➠ {tot}\n"
                f"├🕑 Eta ➠ {eta}\n╰─══👩🏻‍💻Serena👩🏻‍💻══─╯</b>"
            )
        except FloodWait as e:
            time.sleep(e.x)

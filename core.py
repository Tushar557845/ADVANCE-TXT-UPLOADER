# Credit: Serena
import os
import time
import datetime
import aiohttp
import aiofiles
import asyncio
import logging
import requests
import subprocess
import concurrent.futures
import re
from utils import progress_bar
from pyrogram.types import Message

def duration(filename):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", filename],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    return float(result.stdout)

def exec_cmd(cmd):
    process = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    return process.stdout.decode()

def pull_run(work, cmds):
    with concurrent.futures.ThreadPoolExecutor(max_workers=work) as executor:
        list(executor.map(exec_cmd, cmds))

async def aio(url, name):
    k = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(k, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return k

async def download(url, name):
    return await aio(url, name)

def parse_vid_info(info):
    info = info.strip().split("\n")
    new_info = []
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i = i.strip().split("|")[0].split(" ", 2)
            if len(i) > 2 and "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                temp.append(i[2])
                new_info.append((i[0], i[2]))
    return new_info

def vid_info(info):
    info = info.strip().split("\n")
    new_info = {}
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i = i.strip().split("|")[0].split(" ", 3)
            if len(i) > 2 and "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                temp.append(i[2])
                new_info[i[2]] = i[0]
    return new_info

async def run_cmd(cmd):
    proc = await asyncio.create_subprocess_shell(
        cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode == 1:
        return False
    return stdout.decode() if stdout else stderr.decode()

def old_download(url, file_name, chunk_size=10240):
    if os.path.exists(file_name):
        os.remove(file_name)
    r = requests.get(url, allow_redirects=True, stream=True)
    with open(file_name, 'wb') as fd:
        for chunk in r.iter_content(chunk_size=chunk_size):
            if chunk:
                fd.write(chunk)
    return file_name

def human_readable_size(size, decimal_places=2):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if size < 1024.0 or unit == 'PB':
            break
        size /= 1024.0
    return f"{size:.{decimal_places}f} {unit}"

def time_name():
    return f"{datetime.date.today()} {datetime.datetime.now().strftime('%H%M%S')}.mp4"

# Global counter for retries
failed_counter = 0

async def download_video(url, cmd, name):
    global failed_counter
    download_cmd = f'{cmd} -R 25 --fragment-retries 25 --external-downloader aria2c --downloader-args "aria2c: -x 16 -j 32"'
    print(download_cmd)
    logging.info(download_cmd)
    k = subprocess.run(download_cmd, shell=True)
    
    # Retry logic for known problematic domains
    if ("visionias" in cmd or "penpencilvod" in cmd) and k.returncode != 0 and failed_counter <= 10:
        failed_counter += 1
        await asyncio.sleep(5)
        return await download_video(url, cmd, name)
    
    failed_counter = 0
    # Determine output file name
    possible_names = [name, f"{name}.webm", f"{name.split('.')[0]}.mkv",
                      f"{name.split('.')[0]}.mp4", f"{name}.mp4.webm"]
    for fname in possible_names:
        if os.path.isfile(fname):
            return fname
    return name

async def send_doc(bot, m: Message, cc, ka, cc1, prog, count, name):
    reply = await m.reply_text(f"🚀🚀🚀UPLOADING🚀🚀🚀 » `{name}`\n\n🤖BOT MADE BY ➤ SERENA")
    time.sleep(1)
    await m.reply_document(ka, caption=cc1)
    count += 1
    await reply.delete(True)
    time.sleep(1)
    os.remove(ka)
    time.sleep(3)

async def send_vid(bot, m: Message, cc, filename, thumb, name, prog):
    subprocess.run(f'ffmpeg -i "{filename}" -ss 00:00:12 -vframes 1 "{filename}.jpg"', shell=True)
    await prog.delete(True)
    reply = await m.reply_text(f"**🚀🚀🚀UPLOADING🚀🚀🚀** » `{name}`\n\n🤖BOT MADE BY ➤ SERENA")
    thumbnail = f"{filename}.jpg" if thumb == "no" else thumb
    dur = int(duration(filename))
    try:
        await m.reply_video(filename, caption=cc, supports_streaming=True,
                            height=720, width=1280, thumb=thumbnail,
                            duration=dur, progress=progress_bar, progress_args=(reply, time.time()))
    except Exception:
        await m.reply_document(filename, caption=cc, progress=progress_bar, progress_args=(reply, time.time()))
    os.remove(filename)
    os.remove(f"{filename}.jpg")
    await reply.delete(True)

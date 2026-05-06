# Credit: Serena
import os, re, sys, time, random, asyncio, requests, subprocess, logging, cloudscraper
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.errors import FloodWait
from vars import API_ID, API_HASH, BOT_TOKEN
import core as helper
from utils import progress_bar

# ---------- Configuration ----------
OWNER_ID = 5840594311   # Change this!
SUDO_USERS = [OWNER_ID]
logging.basicConfig(level=logging.INFO)
COOKIES_FILE = "youtube_cookies.txt"
UPLOAD_FOLDER = "downloads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- Auth check ----------
def is_authorized(user_id: int) -> bool:
    return user_id == OWNER_ID or user_id in SUDO_USERS

# ---------- Bot init ----------
bot = Client("SerenaBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# ---------- Helper: random emoji ----------
async def show_random_emojis(msg):
    emojis = ['🎊', '🔮', '😎', '⚡️', '🚀', '✨', '💥', '🎉', '🥂', '🍾', '🦠', '🤖', '❤️‍🔥', '🕊️', '💃', '🥳','🐅','🦁']
    return await msg.reply_text(random.choice(emojis))

# ---------- Start command ----------
image_urls = [
    "https://graph.org/file/996e7252ff3ffc679b3ea-ffc78c21ecf8396f98.jpg",
    "https://graph.org/file/439c62c6244b05050c93b-f02497c99181cdead5.jpg"
]
caption = (
    "**Hello 👋**\n\n"
    "➠ **I am Serena – TXT to Video Uploader Bot.**\n"
    "➠ **Use /tushar to start uploading.**\n"
    "➠ **Use /help for guide.**"
)
keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("🇮🇳 Bot Made By 🇮🇳", url="https://t.me/newstudent1885")],
    [InlineKeyboardButton("🔔 Update Channel 🔔", url="https://t.me/+dXRSrF1762o5NmRl")],
    [InlineKeyboardButton("🦋 Follow Us 🦋", url="https://t.me/+-fFQMVMRwMU4ZDBl")]
])

@bot.on_message(filters.command("start"))
async def start_cmd(client, message):
    await message.reply_photo(random.choice(image_urls), caption=caption, reply_markup=keyboard)

@bot.on_message(filters.command("help"))
async def help_cmd(client, msg):
    await msg.reply_text(
        "`/start` - Start the bot\n"
        "`/tushar` - Upload txt file\n"
        "`/restart` - Restart bot (sudo)\n"
        "`/stop` - Stop process\n"
        "`/cookies` - Upload cookies file\n"
        "`/e2t` - Edit txt file\n"
        "`/yt2txt` - Extract YouTube playlist (owner)\n"
        "`/sudo add/remove` - Manage sudo users\n"
        "`/userlist` - List sudo users"
    )

@bot.on_message(filters.command("restart") & filters.user(SUDO_USERS))
async def restart_cmd(_, m):
    await m.reply_text("🔮 Restarting...")
    os.execl(sys.executable, sys.executable, *sys.argv)

@bot.on_message(filters.command("stop") & filters.user(SUDO_USERS))
async def stop_cmd(_, m):
    await m.reply_text("**Stopped** 🚦")
    sys.exit(0)

# ---------- Sudo management ----------
@bot.on_message(filters.command("sudo") & filters.user(OWNER_ID))
async def sudo_cmd(bot, m):
    args = m.text.split()
    if len(args) < 3:
        await m.reply_text("Usage: `/sudo add <user_id>` or `/sudo remove <user_id>`")
        return
    action, uid = args[1], int(args[2])
    if action == "add":
        if uid not in SUDO_USERS:
            SUDO_USERS.append(uid)
            await m.reply_text(f"✅ User {uid} added to sudo.")
        else:
            await m.reply_text("Already in sudo.")
    elif action == "remove":
        if uid == OWNER_ID:
            await m.reply_text("Cannot remove owner.")
        elif uid in SUDO_USERS:
            SUDO_USERS.remove(uid)
            await m.reply_text(f"✅ Removed {uid}.")
        else:
            await m.reply_text("Not in sudo list.")

@bot.on_message(filters.command("userlist") & filters.user(SUDO_USERS))
async def userlist_cmd(_, m):
    await m.reply_text("**Sudo Users:**\n" + "\n".join(f"`{u}`" for u in SUDO_USERS))

# ---------- Cookies upload ----------
@bot.on_message(filters.command("cookies") & filters.private)
async def cookies_cmd(client, m):
    if not is_authorized(m.from_user.id):
        return await m.reply_text("🚫 Unauthorized.")
    await m.reply_text("Please upload a `.txt` cookies file.")
    input_msg = await client.listen(m.chat.id)
    if not input_msg.document or not input_msg.document.file_name.endswith(".txt"):
        return await m.reply_text("Invalid file.")
    path = await input_msg.download()
    with open(path, 'r') as f:
        content = f.read()
    with open(COOKIES_FILE, 'w') as f:
        f.write(content)
    os.remove(path)
    await m.reply_text("✅ Cookies updated.")

# ---------- e2t: edit txt file ----------
@bot.on_message(filters.command("e2t"))
async def edit_txt(client, m):
    await m.reply_text("Send your `.txt` file.")
    file_msg = await client.listen(m.chat.id)
    if not file_msg.document:
        return await m.reply_text("No file.")
    path = await file_msg.download()
    await m.reply_text("Send output filename (or `d` for default).")
    name_msg = await client.listen(m.chat.id)
    out_name = file_msg.document.file_name if name_msg.text.lower() == 'd' else name_msg.text + ".txt"
    out_path = os.path.join(UPLOAD_FOLDER, out_name)
    
    # Process: sort subjects, group links and topics
    subjects = {}
    current = None
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if ':' in line:
                title, url = line.split(':', 1)
                title = title.strip()
                url = url.strip()
                subjects.setdefault(title, {"links": [], "topics": []})["links"].append(url)
                current = title
            elif line.startswith('-') and current:
                subjects[current]["topics"].append(line[1:].strip())
    with open(out_path, 'w', encoding='utf-8') as f:
        for title, data in sorted(subjects.items()):
            for link in data["links"]:
                f.write(f"{title}:{link}\n")
            for topic in data["topics"]:
                f.write(f"- {topic}\n")
    await m.reply_document(out_path, caption="📥 Edited by Serena")
    os.remove(path)
    os.remove(out_path)

# ---------- yt2txt: YouTube playlist to txt ----------
def get_videos_ytdlp(url):
    import yt_dlp
    ydl_opts = {'quiet': True, 'extract_flat': True, 'skip_download': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        if 'entries' in info:
            title = info.get('title', 'Unknown')
            videos = {entry.get('title', 'Unknown'): entry.get('url') for entry in info['entries'] if entry.get('url')}
            return title, videos
    return None, None

@bot.on_message(filters.command("yt2txt") & filters.user(OWNER_ID))
async def yt2txt_cmd(client, m):
    await m.reply_text("Send YouTube playlist/channel URL.")
    msg = await client.listen(m.chat.id)
    url = msg.text
    title, videos = get_videos_ytdlp(url)
    if not videos:
        return await m.reply_text("Failed to extract.")
    filename = f"{re.sub(r'[^\w\s-]', '', title)}.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        for t, u in videos.items():
            f.write(f"{t}: {u}\n")
    await m.reply_document(filename, caption=f"`{title}`\n\n📥 Extracted by Serena")
    os.remove(filename)

# ---------- Main upload command /tushar ----------
@bot.on_message(filters.command("tushar"))
async def upload_cmd(bot_client, m: Message):
    if not is_authorized(m.chat.id):
        return await m.reply_text("🚫 Unauthorized.")
    
    # 1. Get txt file
    editable = await m.reply_text("⚡ Send TXT file")
    input_msg = await bot.listen(editable.chat.id)
    txt_path = await input_msg.download()
    await input_msg.delete()
    
    # 2. Parse links
    with open(txt_path, 'r') as f:
        lines = f.read().splitlines()
    links = []
    pdf_count = img_count = zip_count = video_count = 0
    for line in lines:
        if "://" in line:
            scheme, rest = line.split("://", 1)
            url = scheme + "://" + rest
            links.append((line.split("://")[0] if line.split("://")[0] else "http", rest))
            if '.pdf' in rest.lower():
                pdf_count += 1
            elif rest.lower().endswith(('.png','.jpeg','.jpg')):
                img_count += 1
            elif '.zip' in rest.lower():
                zip_count += 1
            else:
                video_count += 1
    os.remove(txt_path)
    if not links:
        return await editable.edit("No valid links found.")
    
    # 3. Ask for download start index
    await editable.edit(f"Total links: {len(links)}\nImg:{img_count} Pdf:{pdf_count} Zip:{zip_count} Video:{video_count}\n\nSend start index (or 1 for all).")
    idx_msg = await bot.listen(editable.chat.id)
    start_idx = int(idx_msg.text) if idx_msg.text.isdigit() else 1
    await idx_msg.delete()
    
    # 4. Batch name
    base_name = os.path.splitext(os.path.basename(txt_path))[0]
    await editable.edit("Send batch name (or `1` for default).")
    batch_msg = await bot.listen(editable.chat.id)
    batch_name = base_name if batch_msg.text == '1' else batch_msg.text
    await batch_msg.delete()
    
    # 5. Resolution
    await editable.edit("Send resolution: 144/240/360/480/720/1080")
    res_msg = await bot.listen(editable.chat.id)
    res_map = {"144":"256x144","240":"426x240","360":"640x360","480":"854x480","720":"1280x720","1080":"1920x1080"}
    resolution = res_map.get(res_msg.text, "UN")
    await res_msg.delete()
    
    # 6. Credit name
    await editable.edit("Send your name (or `1` for default 'Serena').")
    name_msg = await bot.listen(editable.chat.id)
    credit = "[Serena](https://t.me/newstudent1885)" if name_msg.text == '1' else name_msg.text
    await name_msg.delete()
    
    # 7. PW token (not used, kept for compatibility)
    await editable.edit("Send PW token (or `3` for none).")
    token_msg = await bot.listen(editable.chat.id)
    pw_token = token_msg.text if token_msg.text != '3' else ""
    await token_msg.delete()
    
    # 8. Thumbnail
    await editable.edit("Send thumbnail URL or `no` to skip.")
    thumb_msg = await bot.listen(editable.chat.id)
    thumb = thumb_msg.text if thumb_msg.text != 'no' else "no"
    await thumb_msg.delete()
    await editable.delete()
    
    # 9. Process each link
    failed_count = 0
    for i in range(start_idx-1, len(links)):
        scheme, url_part = links[i]
        url = f"{scheme}://{url_part}"
        # Clean URL if needed
        url = url.replace("file/d/","uc?export=download&id=").replace("www.youtube-nocookie.com/embed","youtu.be")
        
        # Prepare name
        raw_title = lines[i].split("://")[0] if "://" in lines[i] else lines[i]
        raw_title = re.sub(r'[\t:/+*#|@.]', '', raw_title).strip()
        name = f"{str(i+1).zfill(3)}) {raw_title[:60]}"
        
        # Handle special URLs (keeping original logic but simplified)
        if "visionias" in url:
            async with aiohttp.ClientSession() as sess:
                async with sess.get(url, headers={'User-Agent':'Mozilla/5.0'}) as resp:
                    text = await resp.text()
                    m3u8_match = re.search(r'(https://.*?playlist\.m3u8.*?)\"', text)
                    if m3u8_match:
                        url = m3u8_match.group(1)
        elif "classplusapp.com/drm/" in url:
            url = f"https://dragoapi.vercel.app/video/{url}"
        elif "tencdn.classplusapp.com" in url or "media-cdn.classplusapp.com" in url:
            headers = {'x-access-token': 'eyJjb3Vyc2VJZCI6IjQ1NjY4NyIsInR1dG9ySWQiOm51bGwsIm9yZ0lkIjo0ODA2MTksImNhdGVnb3J5SWQiOm51bGx9'}
            resp = requests.get('https://api.classplusapp.com/cams/uploader/video/jw-signed-url', params={'url': url}, headers=headers)
            url = resp.json().get('url', url)
        elif "penpencilvod" in url:
            # No change
            pass
        
        # yt-dlp format string
        if "youtu" in url:
            ytf = f"b[height<={res_msg.text}][ext=mp4]/bv[height<={res_msg.text}][ext=mp4]+ba[ext=m4a]/b[ext=mp4]"
        else:
            ytf = f"b[height<={res_msg.text}]/bv[height<={res_msg.text}]+ba/b/bv+ba"
        
        cmd = f'yt-dlp --cookies {COOKIES_FILE} -f "{ytf}" "{url}" -o "{name}.mp4"'
        
        # Build caption
        caption = f'**[🎬] Vid_Id : {str(i+1).zfill(3)}.\n\n☘️ Title ➤ {raw_title}.({resolution}).Serena.mkv\n\n📚 Batch ➤ {batch_name}\n\n📥 Extracted By ➤ {credit}**'
        
        # For images, pdf, zip – handle directly
        if any(ext in url.lower() for ext in [".jpg", ".jpeg", ".png"]):
            try:
                scraper = cloudscraper.create_scraper()
                resp = scraper.get(url)
                if resp.status_code == 200:
                    img_path = f"{name}.jpg"
                    with open(img_path, 'wb') as f:
                        f.write(resp.content)
                    await bot.send_photo(m.chat.id, photo=img_path, caption=f'**[📁] Img_Id : {str(i+1).zfill(3)}.\n\n☘️ Title ➤ {raw_title}.Serena.jpg\n\n📚 Batch ➤ {batch_name}\n\n📥 Extracted By ➤ {credit}**')
                    os.remove(img_path)
                else:
                    await m.reply_text(f"Failed image: {url}")
            except Exception as e:
                await m.reply_text(str(e))
            continue
        
        elif ".pdf" in url.lower():
            try:
                scraper = cloudscraper.create_scraper()
                resp = scraper.get(url)
                if resp.status_code == 200:
                    pdf_path = f"{name}.pdf"
                    with open(pdf_path, 'wb') as f:
                        f.write(resp.content)
                    await bot.send_document(m.chat.id, document=pdf_path, caption=f'**[📁] Pdf_Id : {str(i+1).zfill(3)}.\n\n☘️ Title ➤ {raw_title}.Serena.pdf\n\n📚 Batch ➤ {batch_name}\n\n📥 Extracted By ➤ {credit}**')
                    os.remove(pdf_path)
                else:
                    await m.reply_text(f"Failed PDF: {url}")
            except Exception as e:
                await m.reply_text(str(e))
            continue
        
        elif ".zip" in url.lower():
            try:
                subprocess.run(f'yt-dlp -o "{name}.zip" "{url}"', shell=True)
                if os.path.exists(f"{name}.zip"):
                    await bot.send_document(m.chat.id, document=f"{name}.zip", caption=f'**[📁] Zip_Id : {str(i+1).zfill(3)}.\n\n☘️ Title ➤ {raw_title}.Serena.zip\n\n📚 Batch ➤ {batch_name}\n\n📥 Extracted By ➤ {credit}**')
                    os.remove(f"{name}.zip")
            except:
                await m.reply_text(f"Failed ZIP: {url}")
            continue
        
        # Otherwise download video
        emoji_msg = await show_random_emojis(m)
        remaining = len(links) - (i+1)
        show = f"**🍁 DOWNLOADING 🍁**\n\n**📝 Name:** `{name}`\n🔗 Total: {len(links)}\n🗂️ Index: {i+1}/{len(links)}\n🌐 Remaining: {remaining}\n❄ Quality: {resolution}\n🔗 URL: `{url}`\n\n🤖 BOT BY SERENA"
        prog = await m.reply_text(show)
        
        try:
            res_file = await helper.download_video(url, cmd, name)
            await prog.delete()
            await emoji_msg.delete()
            await helper.send_vid(bot, m, caption, res_file, thumb, name, prog)
        except Exception as e:
            await m.reply_text(f'‼️ Download Failed ‼️\n\n📝 Name: `{name}`\n🔗 URL: <a href="{url}">Link</a>\nError: {e}')
            failed_count += 1
        finally:
            # Cleanup leftover files
            for ext in ['.mp4','.mkv','.webm']:
                f = name + ext
                if os.path.exists(f):
                    os.remove(f)
    
    await m.reply_text(
        f"✨ BATCH SUMMARY ✨\n"
        f"▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
        f"📛 Index Range: {start_idx} to {len(links)}\n"
        f"📚 Batch Name: {batch_name}\n▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
        f"✨ TXT SUMMARY: {len(links)}\n"
        f"▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
        f"🔹 Video: {video_count}\n🔹 Pdf: {pdf_count}\n🔹 Img: {img_count}\n🔹 Zip: {zip_count}\n🔹 Failed: {failed_count}\n▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n✅ STATUS: COMPLETED"
    )
    await m.reply_text(f"📥 Extracted By 『{credit}』")

# ---------- Run ----------
if __name__ == "__main__":
    bot.run()

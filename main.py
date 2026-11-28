from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from PIL import Image, ImageDraw
import json, os, random

TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("ERROR: TOKEN belum di-set di Koyeb!")
    raise SystemExit("Set TOKEN di Environment Variables Koyeb")

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f: return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f: json.dump(data, f)

def get_user(user, data):
    uid = str(user.id)
    if uid not in data:
        data[uid] = {"nama": user.first_name, "poin": 0, "id": f"MOG-{random.randint(1000,9999)}", "status": "Jomblo 💔", "username": user.username or "-"}
        save_data(data)
    return data[uid]

def get_rank(poin):
    if poin >= 500: return "Sultan Gabut 👑"
    if poin >= 200: return "Master Gabut 🔥"
    if poin >= 100: return "Anak Gabut 😜"
    return "Newbie Gabut 🌱"

def bikin_kartu(nama, poin, rank, member_id, status, jenis, foto_path=None):
    if jenis == "cowok":
        bg = (15, 15, 25)
        accent = (212, 175, 55)
        teks = (255, 240, 200)
        judul = "MARKAS ORANG GABUT - COWOK"
        footer = "KARTU MEMBER RESMI"
    else:
        bg = (255, 220, 235)
        accent = (200, 90, 140)
        teks = (90, 20, 50)
        judul = "MARKAS ORANG GABUT - CEWEK"
        footer = "KARTU MEMBER RESMI"
    img = Image.new("RGB", (1000, 600), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, 980, 580], outline=accent, width=5)
    d.rectangle([35, 35, 965, 565], outline=accent, width=2)
    for x in [60, 120, 180, 800, 860, 920]:
        d.ellipse([x, 45, x+15, 60], fill=accent)
    if foto_path and os.path.exists(foto_path):
        try:
            foto = Image.open(foto_path).convert("RGB")
            w, h = foto.size
            s = min(w, h)
            foto = foto.crop(((w-s)//2, (h-s)//2, (w+s)//2, (h+s)//2))
            foto = foto.resize((180, 180))
            mask = Image.new("L", (180, 180), 0)
            md = ImageDraw.Draw(mask)
            md.ellipse([0, 0, 180, 180], fill=255)
            d.ellipse([770, 130, 960, 320], outline=accent, width=6)
            img.paste(foto, (775, 135), mask)
        except Exception as e:
            print(f"Foto gagal: {e}")
    d.text((60, 80), judul, fill=accent)
    d.text((60, 160), f"Nama   : {nama}", fill=teks)
    d.text((60, 220), f"Rank   : {rank}", fill=teks)
    d.text((60, 280), f"Poin   : {poin}", fill=teks)
    d.text((60, 340), f"ID     : {member_id}", fill=teks)
    d.text((60, 400), f"Status : {status}", fill=teks)
    d.text((60, 490), footer, fill=accent)
    img.save("kartu.png")
    return "kartu.png"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Halo! Aku Ketua Gabut 👑\n\n/absen - dapet +10 poin\n/profil cewek - kartu pink + foto kamu\n/profil cowok - kartu midnight + foto kamu\n/status jomblo / pacar - ganti status\n/rank - liat ranking\n/tod - Truth or Dare\n/jodoh - cari jodoh random\n/gabut - kata gabut")

async def absen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    u = get_user(update.effective_user, data)
    u["poin"] += 10
    save_data(data)
    await update.message.reply_text(f"✅ {u['nama']} udah absen!\n+10 poin! Total: {u['poin']} poin\nRank: {get_rank(u['poin'])}\nStatus: {u['status']}")

async def profil(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    user = update.effective_user
    u = get_user(user, data)
    jenis = "cowok" if context.args and context.args[0].lower() == "cowok" else "cewek"
    foto_path = None
    try:
        photos = await context.bot.get_user_profile_photos(user.id, limit=1)
        if photos.total_count > 0:
            file = await context.bot.get_file(photos.photos[0][-1].file_id)
            foto_path = f"foto_{user.id}.jpg"
            await file.download_to_drive(foto_path)
    except Exception as e:
        print(f"Gagal ambil foto: {e}")
        foto_path = None
    path = bikin_kartu(u["nama"], u["poin"], get_rank(u["poin"]), u["id"], u["status"], jenis, foto_path)
    await update.message.reply_photo(photo=open(path, "rb"), caption=f"Kartu ID kamu, {u['nama']}! 💳")
    if foto_path and os.path.exists(foto_path):
        os.remove(foto_path)

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    u = get_user(update.effective_user, data)
    if context.args and context.args[0].lower() == "pacar":
        u["status"] = "Punya Pacar ❤️"
    elif context.args and context.args[0].lower() == "jomblo":
        u["status"] = "Jomblo 💔"
    else:
        await update.message.reply_text("Ketik: /status jomblo atau /status pacar")
        return
    save_data(data)
    await update.message.reply_text(f"Status kamu sekarang: {u['status']}")

async def rank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    if not data:
        await update.message.reply_text("Belum ada yang absen!")
        return
    sorted_users = sorted(data.values(), key=lambda x: x["poin"], reverse=True)[:10]
    teks = "🏆 RANKING GABUT 🏆\n\n"
    for i, u in enumerate(sorted_users, 1):
        teks += f"{i}. {u['nama']} - {u['poin']} poin - {get_rank(u['poin'])} - {u['status']}\n"
    await update.message.reply_text(teks)

TOD_LIST = ["Truth: Siapa crush kamu di grup ini?","Dare: Kirim foto terakhir di galeri kamu!","Truth: Pernah suka sama member grup ini?","Dare: Ganti nama jadi 'Aku Gabut' 1 jam!","Truth: Chat terakhir sama siapa?","Dare: VN nyanyi lagu galau!","Truth: Pernah stalking siapa di grup ini?","Dare: Chat crush kamu 'hai' sekarang!"]
async def tod(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🎲 {random.choice(TOD_LIST)}")

async def jodoh(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    users = list(data.values())
    if len(users) < 2:
        await update.message.reply_text("Membernya masih dikit, ajak yang lain absen dulu!")
        return
    a, b = random.sample(users, 2)
    await update.message.reply_text(f"💘 JODOH HARI INI 💘\n\n{a['nama']} ❤️ {b['nama']}\n\nCocok gak? Kalo cocok langsung /status pacar aja! 😜")

GABUT_LIST = ["Gabut? Sini absen dulu, lumayan dapet poin.","Ketua Gabut lagi gabut juga nih, temenin dong.","Daripada gabut, mending /tod aja, seru!","Gabut itu seni, yang penting jangan ngilang.","Lagi gabut? Cek /profil kamu, udah keren belum kartunya?","Gabut level Sultan itu yang absen tiap hari tapi tetep gabut."]
async def gabut(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(GABUT_LIST))

if __name__ == "__main__":
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("absen", absen))
    app.add_handler(CommandHandler("profil", profil))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("rank", rank))
    app.add_handler(CommandHandler("tod", tod))
    app.add_handler(CommandHandler("jodoh", jodoh))
    app.add_handler(CommandHandler("gabut", gabut))
    print("Bot jalan! Markas Orang Gabut siap!")
    app.run_polling()

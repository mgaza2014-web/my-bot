import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

TOKEN = "حط التوكن هون"

def parse(text):
    t = text.lower()
    cmds = []
    if "ابيض" in t or "black" in t: cmds.append("black")
    if "سيبيا" in t or "sepia" in t: cmds.append("sepia")
    if "blur" in t or "تمويه" in t: cmds.append("blur")
    if "تفتيح" in t or "bright" in t: cmds.append("bright")
    if "اقلب" in t or "flip" in t: cmds.append("flip")
    if "يمين" in t: cmds.append("right")
    if "يسار" in t: cmds.append("left")
    return cmds

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا فيك 🎨\nابعت صورة واكتب معها: ابيض واسود، سيبيا، blur، تفتيح، اقلب، لف يمين")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    f = await msg.photo[-1].get_file()
    path = "temp.jpg"
    await f.download_to_drive(path)
    context.user_data['photo'] = path
    if msg.caption:
        await do_edit(update, context, msg.caption, path)
    else:
        await msg.reply_text("وصلت الصورة ✅\nاكتب شو بدك أعمل فيها؟")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    path = context.user_data.get('photo')
    if not path:
        await update.message.reply_text("ابعت صورة أولاً")
        return
    await do_edit(update, context, update.message.text, path)

async def do_edit(update, context, text, path):
    cmds = parse(text)
    if not cmds:
        await update.message.reply_text("ما فهمت، جرب: ابيض واسود، سيبيا، blur، تفتيح")
        return
    img = Image.open(path).convert("RGB")
    for c in cmds:
        if c=="black": img = img.convert("L").convert("RGB")
        if c=="sepia":
            r,g,b = img.split()
            img = Image.merge("RGB", (r.point(lambda i: i*1.07), g.point(lambda i: i*0.9), b.point(lambda i: i*0.7)))
        if c=="blur": img = img.filter(ImageFilter.GaussianBlur(6))
        if c=="bright": img = ImageEnhance.Brightness(img).enhance(1.6)
        if c=="flip": img = ImageOps.mirror(img)
        if c=="right": img = img.rotate(-90, expand=True)
        if c=="left": img = img.rotate(90, expand=True)
    img.save("out.jpg")
    await update.message.reply_photo(photo=open("out.jpg",'rb'), caption=f"تم ✅ : {text}")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.run_polling()

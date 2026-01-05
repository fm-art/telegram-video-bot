import logging
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import firebase_admin
from firebase_admin import credentials, firestore

# --- CONFIG ---
API_TOKEN = '8250788067:AAFY_-8e68Zjfm3-V_fFtHkorSB4Hc83mD4'
ADMIN_ID = 7172378223  # Apni Telegram ID
CHANNEL_ID = '@https://t.me/+6Yu7oaCTkxM1NGU1' # Force Join ke liye
ADMIN_USERNAME = '@papakiparicomeout' # Bina @ ke

# Firebase Setup
# Note: Koyeb par .json file upload karna mushkil ho sakta hai 
# isliye hum direct data use kar sakte hain ya file upload karein.
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(content_types=['video'], user_id=ADMIN_ID)
async def admin_upload(message: types.Message):
    file_id = message.video.file_id
    caption = message.caption or "100 | Video Title"
    price, title = [x.strip() for x in caption.split("|")]
    
    doc_ref = db.collection("videos").add({
        "title": title, "price": price, "file_id": file_id
    })
    vid_key = doc_ref[1].id # Firebase ID
    
    bot_user = await bot.get_me()
    link = f"https://t.me/{bot_user.username}?start={vid_key}"
    await message.reply(f"✅ Video Saved!\n💰 Price: {price}\n🔗 Link: {link}")

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    args = message.get_args()
    if not args:
        return await message.answer("Welcome! Link ke zariye video khareedein.")

    # Force Join Check
    user = await bot.get_chat_member(CHANNEL_ID, message.from_user.id)
    if user.status == 'left':
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton("Join Channel", url=f"https://t.me/{CHANNEL_ID[1:]}"))
        markup.add(InlineKeyboardButton("Verified ✅", callback_data=f"check_{args}"))
        return await message.answer("Pehle channel join karein!", reply_markup=markup)

    # Show Video Details
    doc = db.collection("videos").document(args).get()
    if doc.exists:
        data = doc.to_dict()
        msg = f"🎥 {data['title']}\n💰 Price: ₹{data['price']}\n\nNiche button par click karke Admin ko message karein."
        dm_text = f"Mujhe ye video chahiye:\nTitle: {data['title']}\nID: {args}\nSend QR Code"
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton("Buy Now (DM Admin)", url=f"https://t.me/{ADMIN_USERNAME}?text={dm_text}"))
        await message.answer(msg, reply_markup=markup)

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)

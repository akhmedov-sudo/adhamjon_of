import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.storage.memory import MemoryStorage
from datetime import datetime
import aiohttp

# --- SOZLAMALAR ---
TOKEN = "8202122042:AAGyXkg5gm31AT6HQuE9D-I30yoIF7g-4B8" # BotFather'dan olingan token
ADMINS = [8539657937]

# --- LOGGING ---
logging.basicConfig(level=logging.INFO)

# --- BOT VA DISPATCHER ---
bot = Bot(token=TOKEN, parse_mode="HTML")
dp = Dispatcher(storage=MemoryStorage())

# --- KLAVIATURA ---
def main_menu():
    keyboard = [
        [types.KeyboardButton(text="🌙 Bugungi Taqvim"), types.KeyboardButton(text="📍 Joylashuvni yuborish", request_location=True)],
        [types.KeyboardButton(text="📿 Tasbeh"), types.KeyboardButton(text="🤲 Duolar")],
        [types.KeyboardButton(text="📅 To'liq Taqvim (PDF)"), types.KeyboardButton(text="⚙️ Sozlamalar")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def tasbeh_inline():
    builder = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Subhanalloh (0)", callback_data="count_1")],
        [types.InlineKeyboardButton(text="Alhamdulillah (0)", callback_data="count_2")],
        [types.InlineKeyboardButton(text="Allohu Akbar (0)", callback_data="count_3")],
        [types.InlineKeyboardButton(text="🔄 Tozalash", callback_data="reset_tasbeh")]
    ])
    return builder

# --- API BILAN ISHLASH (RAMAZON VAQTLARI) ---
async def get_ramadan_data(lat, lon):
    url = f"http://api.aladhan.com/v1/timingsByAddress?address=Tashkent&method=2" # Standart Toshkent
    if lat and lon:
        url = f"http://api.aladhan.com/v1/timings?latitude={lat}&longitude={lon}&method=2"
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                return data['data']['timings']
    return None

# --- HANDLERS (XABARLARNI QAYTA ISHLASH) ---

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    welcome_text = (
        f"Assalomu alaykum, <b>{message.from_user.full_name}</b>!\n"
        "Ramazon oyi muborak bo'lsin. Ushbu bot orqali siz:\n"
        "• Saharlik va Iftorlik vaqtlarini bilishingiz\n"
        "• Kunlik duolarni o'qishingiz\n"
        "• Elektron tasbehdan foydalanishingiz mumkin."
    )
    await message.answer(welcome_text, reply_markup=main_menu())

@dp.message(F.text == "🌙 Bugungi Taqvim")
async def show_today(message: types.Message):
    # Bu yerda API orqali vaqtlar olinadi
    times = await get_ramadan_data(None, None)
    if times:
        text = (
            "<b>Toshkent shahri uchun vaqtlar:</b>\n\n"
            f"🚀 Saharlik (Og'iz yopish): <b>{times['Fajr']}</b>\n"
            f"🌅 Quyosh: {times['Sunrise']}\n"
            f"🕌 Peshin: {times['Dhuhr']}\n"
            f"🌇 Asr: {times['Asr']}\n"
            f"🌙 Iftorlik (Og'iz ochish): <b>{times['Maghrib']}</b>\n"
            f"🌃 Xufton: {times['Isha']}\n\n"
            "<i>Alloh tutgan ro'zalaringizni qabul qilsin!</i>"
        )
        await message.answer(text)

@dp.message(F.text == "🤲 Duolar")
async def show_duas(message: types.Message):
    dua_text = (
        "<b>Saharlik (og'iz yopish) duosi:</b>\n"
        "<i>Navaytu an asuma sovma shahri ramazona minal fajri ilal mag'ribi, xolisan lillahi ta'ala. Allohu akbar.</i>\n\n"
        "<b>Iftorlik (og'iz ochish) duosi:</b>\n"
        "<i>Allohumma laka sumtu va bika amantu va 'alayka tavakkaltu va 'ala rizqika aftartu, faghfirli ma qoddamtu va ma axxortu birohmatika ya arhamar rohimiyn.</i>"
    )
    await message.answer(dua_text)

@dp.message(F.text == "📿 Tasbeh")
async def show_tasbeh(message: types.Message):
    await message.answer("Tasbehni tanlang:", reply_markup=tasbeh_inline())

# --- CALLBACKS (TUGMALAR UCHUN) ---
counts = {"1": 0, "2": 0, "3": 0}

@dp.callback_query(F.data.startswith("count_"))
async def update_tasbeh(call: types.CallbackQuery):
    idx = call.data.split("_")[1]
    counts[idx] += 1
    
    # Tugmalarni yangilash
    builder = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=f"Subhanalloh ({counts['1']})", callback_data="count_1")],
        [types.InlineKeyboardButton(text=f"Alhamdulillah ({counts['2']})", callback_data="count_2")],
        [types.InlineKeyboardButton(text=f"Allohu Akbar ({counts['3']})", callback_data="count_3")],
        [types.InlineKeyboardButton(text="🔄 Tozalash", callback_data="reset_tasbeh")]
    ])
    
    await call.message.edit_reply_markup(reply_markup=builder)
    await call.answer()

@dp.callback_query(F.data == "reset_tasbeh")
async def reset_tasbeh(call: types.CallbackQuery):
    for k in counts: counts[k] = 0
    await call.message.edit_reply_markup(reply_markup=tasbeh_inline())
    await call.answer("Tasbeh nolga tushirildi")

# --- ASOSIY ISHGA TUSHIRISH ---
async def start_bot():
    await dp.start_polling(bot)

if __name__ == "__main__":
    print("Bot ishlamoqda...")
    asyncio.run(start_bot())

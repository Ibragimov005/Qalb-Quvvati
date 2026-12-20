
import asyncio
import random
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties


# ==========================================
# 1. BOT SOZLAMALARI
# ==========================================

BOT_TOKEN = "9116020981:AAHP3aNB4Dx-1LK90f9mG66QKVstCon2lww"

DATABASE = "qalb_quvvati.db"


# ==========================================
# 2. QUR'ONI KARIM OYATLARI
# Tarjimalar oyatlarning o'zbekcha mazmunidir.
# ==========================================

OYATLAR = [
    {
        "text": "Albatta, qiyinchilik bilan birga yengillik bordir.",
        "source": "Sharh surasi, 5-oyat"
    },
    {
        "text": "Albatta, qiyinchilik bilan birga yengillik bordir.",
        "source": "Sharh surasi, 6-oyat"
    },
    {
        "text": "Alloh hech bir jonni toqatidan tashqari narsaga taklif qilmaydi.",
        "source": "Baqara surasi, 286-oyat"
    },
    {
        "text": "Albatta, bir qavm o'zlaridagi narsani o'zgartirmagunlaricha, "
                "Alloh ularning holatini o'zgartirmaydi.",
        "source": "Ra'd surasi, 11-oyat"
    },
    {
        "text": "Inson uchun faqat o'zi qilgan sa'y-harakati bordir.",
        "source": "Najm surasi, 39-oyat"
    },
    {
        "text": "Bizning yo'limizda jiddu jahd qilganlarni, "
                "albatta, O'z yo'llarimizga hidoyat qilurmiz.",
        "source": "Ankabut surasi, 69-oyat"
    }
]


# ==========================================
# 3. SAHIH HADISLAR
# ==========================================

HADISLAR = [
    {
        "text": "Albatta, amallar niyatlarga bog'liqdir. "
                "Har bir kishiga niyat qilgan narsasi bo'ladi.",
        "source": "Sahih Buxoriy, 1-hadis"
    },
    {
        "text": "Kim Allohga va oxirat kuniga iymon keltirgan bo'lsa, "
                "yaxshi gapirsin yoki sukut saqlasin.",
        "source": "Sahih Buxoriy, 6018-hadis; Sahih Muslim, 47-hadis"
    },
    {
        "text": "Din nasihatdir.",
        "source": "Sahih Muslim, 55-hadis"
    },
    {
        "text": "Kuchli mo'min Alloh nazdida zaif mo'mindan yaxshiroq "
                "va sevimliroqdir. Har ikkisida ham yaxshilik bor.",
        "source": "Sahih Muslim, 2664-hadis"
    },
    {
        "text": "Musulmon boshqa musulmonlar uning tili "
                "va qo'lidan omonda bo'lgan kishidir.",
        "source": "Sahih Buxoriy, 10-hadis; Sahih Muslim, 40-hadis"
    },
    {
        "text": "Yo'ldan ozor beruvchi narsani olib tashlash ham sadaqadir.",
        "source": "Sahih Buxoriy, 2989-hadis; Sahih Muslim, 1009-hadis"
    }
]


# ==========================================
# 4. ERKAKLAR UCHUN MOTIVATSIYA
# Bular mualliflik ruhidagi eslatmalar,
# hadis yoki oyat sifatida keltirilmaydi.
# ==========================================

MOTIVATSIYA = [
    "Haqiqiy kuch — g'azabni yenga olishda. "
    "O'zingni boshqarishni o'rgan.",

    "Bugun qilgan mehnating ertangi kuningni quradi. "
    "Vaqtingni behuda sarflama.",

    "Erkak kishi va'dasiga sodiq, "
    "mas'uliyatiga jiddiy bo'lishi kerak.",

    "Muvaffaqiyat birdan kelmaydi. "
    "Har kuni oz bo'lsa ham oldinga yur.",

    "Qiyinchilikdan qochma. "
    "Undan saboq ol va kuchliroq bo'l.",

    "Ilm ol, hunar o'rgan, halol mehnat qil. "
    "O'zingga ham, oilangga ham foydali inson bo'l.",

    "Hech kim ko'rmayotgan paytda ham "
    "to'g'ri ish qilish — haqiqiy xarakter.",

    "Sabr qil, reja tuz va harakat qil. "
    "Natijani Allohga topshir.",

    "O'zingni boshqalar bilan emas, "
    "kechagi o'zing bilan solishtir.",

    "Kuchli inson xatosini tan oladi, "
    "undan saboq oladi va yana harakat qiladi.",

    "Halol rizq uchun qilingan mehnatni qadrlagin. "
    "Baraka faqat ko'p pulda emas.",

    "Bugun ota-onangni xursand qil, "
    "ilmga vaqt ajrat va ibodatingni unutma."
]


# ==========================================
# 5. TELEGRAM TUGMALARI
# ==========================================

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📖 Qur'on oyati"),
            KeyboardButton(text="📚 Sahih hadis")
        ],
        [
            KeyboardButton(text="💪 Erkaklar motivatsiyasi")
        ],
        [
            KeyboardButton(text="🔄 Yangi xabar"),
            KeyboardButton(text="ℹ️ Yordam")
        ]
    ],
    resize_keyboard=True
)


# ==========================================
# 6. DATABASE
# ==========================================

def init_database():
    with sqlite3.connect(DATABASE) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS history (
                user_id INTEGER,
                category TEXT,
                item_id INTEGER,
                PRIMARY KEY (user_id, category, item_id)
            )
        """)


def get_random_item(user_id, category, items):

    with sqlite3.connect(DATABASE) as db:

        rows = db.execute(
            "SELECT item_id FROM history "
            "WHERE user_id = ? AND category = ?",
            (user_id, category)
        ).fetchall()

        used = {row[0] for row in rows}

        available = [
            i for i in range(len(items))
            if i not in used
        ]

        if not available:
            db.execute(
                "DELETE FROM history WHERE user_id = ? AND category = ?",
                (user_id, category)
            )

            available = list(range(len(items)))

        item_id = random.choice(available)

        db.execute(
            "INSERT INTO history VALUES (?, ?, ?)",
            (user_id, category, item_id)
        )

        return items[item_id]


# ==========================================
# 7. XABAR YUBORISH FUNKSIYALARI
# ==========================================

async def send_oyat(message: Message):

    item = get_random_item(
        message.from_user.id,
        "oyat",
        OYATLAR
    )

    await message.answer(
        "📖 <b>QUR'ONI KARIMDAN OYAT</b>\n\n"
        f"✨ {item['text']}\n\n"
        f"📚 <b>Manba:</b> {item['source']}\n\n"
        "🤍 Oyat ustida tafakkur qiling.",
        reply_markup=keyboard
    )


async def send_hadis(message: Message):

    item = get_random_item(
        message.from_user.id,
        "hadis",
        HADISLAR
    )

    await message.answer(
        "📚 <b>SAHIH HADIS</b>\n\n"
        f"🌙 {item['text']}\n\n"
        f"📖 <b>Manba:</b> {item['source']}\n\n"
        "🤍 Ilmga amal qilishni Alloh nasib etsin.",
        reply_markup=keyboard
    )


async def send_motivation(message: Message):

    item = get_random_item(
        message.from_user.id,
        "motivatsiya",
        MOTIVATSIYA
    )

    await message.answer(
        "💪 <b>ERKAKLAR UCHUN ESLATMA</b>\n\n"
        f"🔥 {item}\n\n"
        "🤍 Bugun ham yaxshi amallar sari harakat qil!",
        reply_markup=keyboard
    )


# ==========================================
# 8. START
# ==========================================

async def start_handler(message: Message):

    await message.answer(
        "🌙 <b>ASSALOMU ALAYKUM!</b>\n\n"
        "Qalb Quvvati botiga xush kelibsiz!\n\n"
        "Bu bot sizga:\n\n"
        "📖 Qur'oni Karim oyatlari\n"
        "📚 Sahih hadislar\n"
        "💪 Erkaklar uchun motivatsiya\n\n"
        "taqdim etadi.\n\n"
        "Qalbingizni ilm, iymon va yaxshi amallar "
        "bilan boyiting.",
        reply_markup=keyboard
    )


# ==========================================
# 9. BUYRUQLAR
# ==========================================

async def oyat_handler(message: Message):
    await send_oyat(message)


async def hadis_handler(message: Message):
    await send_hadis(message)


async def motivation_handler(message: Message):
    await send_motivation(message)


async def next_handler(message: Message):

    category = random.choice([
        "oyat",
        "hadis",
        "motivatsiya"
    ])

    if category == "oyat":
        await send_oyat(message)

    elif category == "hadis":
        await send_hadis(message)

    else:
        await send_motivation(message)


async def help_handler(message: Message):

    await message.answer(
        "ℹ️ <b>QALB QUVVATI — YORDAM</b>\n\n"
        "/start — Botni boshlash\n"
        "/oyat — Qur'on oyati\n"
        "/hadis — Sahih hadis\n"
        "/motivatsiya — Erkaklar motivatsiyasi\n"
        "/next — Tasodifiy yangi xabar\n"
        "/help — Yordam\n\n"
        "Kerakli bo'limni pastdagi tugmalardan ham tanlashingiz mumkin.",
        reply_markup=keyboard
    )


# ==========================================
# 10. TUGMALAR
# ==========================================

async def button_handler(message: Message):

    text = message.text

    if text == "📖 Qur'on oyati":
        await send_oyat(message)

    elif text == "📚 Sahih hadis":
        await send_hadis(message)

    elif text == "💪 Erkaklar motivatsiyasi":
        await send_motivation(message)

    elif text == "🔄 Yangi xabar":
        await next_handler(message)

    elif text == "ℹ️ Yordam":
        await help_handler(message)


# ==========================================
# 11. BOTNI ISHGA TUSHIRISH
# ==========================================

async def main():

    if (
        not BOT_TOKEN
        or BOT_TOKEN == "BU_YERGA_TELEGRAM_TOKENINGIZNI_QOYING"
    ):
        print("XATO: main.py ichiga bot tokenini kiriting!")
        return

    init_database()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML
        )
    )

    dp = Dispatcher()

    dp.message.register(start_handler, Command("start"))
    dp.message.register(oyat_handler, Command("oyat"))
    dp.message.register(hadis_handler, Command("hadis"))
    dp.message.register(motivation_handler, Command("motivatsiya"))
    dp.message.register(next_handler, Command("next"))
    dp.message.register(help_handler, Command("help"))

    dp.message.register(
        button_handler,
        F.text.in_([
            "📖 Qur'on oyati",
            "📚 Sahih hadis",
            "💪 Erkaklar motivatsiyasi",
            "🔄 Yangi xabar",
            "ℹ️ Yordam"
        ])
    )

    print("=" * 45)
    print("       QALB QUVVATI BOTI")
    print("=" * 45)
    print("Bot ishga tushmoqda...")

    try:
        await dp.start_polling(bot)

    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Bot to'xtatildi.")

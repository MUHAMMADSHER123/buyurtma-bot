"""
EVOS Telegram Bot - Asosiy bot fayli
Ishlatish: python bot.py
"""

import logging
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any

from telegram import (
    KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove,
    InlineKeyboardButton, InlineKeyboardMarkup, Update
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters
)
from telegram.constants import ParseMode

# ══════════════════════════════════════════════════════════════
#  KONFIGURATSIYA - SOZLAMALAR
# ══════════════════════════════════════════════════════════════
TOKEN = "8727059398:AAGzcq26j6rAn_7foa6rMc1HR4sRoTcBFvU"
ADMIN_IDS = [8301332606]  # Admin ID lari
WORK_START = 9  # Ish boshlanish soati
WORK_END = 23  # Ish tugash soati
CONTACT = "+998 71 200-00-11"
WEBSITE = "evos.uz"
DB_FILE = "evos.db"

# Logging sozlamalari
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════
#  HOLATLAR
# ══════════════════════════════════════════════════════════════
class State:
    """Foydalanuvchi holatlari"""
    REG = "registration"
    MENU = "menu"
    COMMENT = "comment"
    ADDRESS = "address"
    ADM_MENU = "admin_menu"
    ADM_CAT_UZ = "admin_category_uz"
    ADM_CAT_RU = "admin_category_ru"
    ADM_PROD_CAT = "admin_product_category"
    ADM_PROD_UZ = "admin_product_uz"
    ADM_PROD_RU = "admin_product_ru"
    ADM_PROD_DESC_UZ = "admin_product_desc_uz"
    ADM_PROD_DESC_RU = "admin_product_desc_ru"
    ADM_PROD_PRICE = "admin_product_price"
    ADM_PROD_IMG = "admin_product_image"
    ADM_DEL_PROD = "admin_delete_product"
    ADM_DEL_CAT = "admin_delete_category"
    ADM_BROADCAST = "admin_broadcast"
    ADM_EDIT_SEL = "admin_edit_select"
    ADM_EDIT_VAL = "admin_edit_value"


# ══════════════════════════════════════════════════════════════
#  MATNLAR VA TUGMALAR
# ══════════════════════════════════════════════════════════════
class Texts:
    """Matnlar va tugmalar"""

    # Tugma matnlari
    BUTTONS = {
        "uz": {
            "uz_btn": "🇺🇿 O'ZBEK TILI",
            "ru_btn": "🇷🇺 РУССКИЙ ЯЗЫК",
            "order": "🍔 Buyurtma qilish",
            "myorders": "🛍 Buyurtmalarim",
            "family": "👨‍👩‍👧 EVOS oilasi",
            "comment": "✍️ Fikr bildirish",
            "settings": "⚙️ Sozlamalar",
            "worktime": "🕐 Ish vaqti",
            "operator": "📞 Operator",
            "back": "⬅️ Orqaga",
            "mainmenu": "🏠 Bosh menyu",
            "confirm": "✅ Buyurtma berish",
            "clrcart": "🗑 Savatchani tozalash",
            "delivery": "🚗 Yetkazib berish",
            "takeaway": "🏃 Olib ketish",
            "adm_orders": "📦 Buyurtmalar",
            "adm_add_cat": "➕ Kategoriya qo'shish",
            "adm_del_cat": "🗑 Kategoriya o'chirish",
            "adm_add_prod": "🍔 Mahsulot qo'shish",
            "adm_del_prod": "❌ Mahsulot o'chirish",
            "adm_edit_prod": "✏️ Mahsulot tahrirlash",
            "adm_users": "👥 Foydalanuvchilar",
            "adm_stats": "📊 Statistika",
            "adm_comments": "💬 Fikrlar",
            "adm_broadcast": "📢 Hammaga xabar",
            "adm_exit": "🔙 Foydalanuvchi menyusi"
        },
        "ru": {
            "uz_btn": "🇺🇿 O'ZBEK TILI",
            "ru_btn": "🇷🇺 РУССКИЙ ЯЗЫК",
            "order": "🍔 Заказать",
            "myorders": "🛍 Мои заказы",
            "family": "👨‍👩‍👧 Семейство EVOS",
            "comment": "✍️ Оставить отзыв",
            "settings": "⚙️ Настройки",
            "worktime": "🕐 Часы работы",
            "operator": "📞 Оператор",
            "back": "⬅️ Назад",
            "mainmenu": "🏠 Главное меню",
            "confirm": "✅ Оформить заказ",
            "clrcart": "🗑 Очистить корзину",
            "delivery": "🚗 Доставка",
            "takeaway": "🏃 Самовывоз",
            "adm_orders": "📦 Заказы",
            "adm_add_cat": "➕ Добавить категорию",
            "adm_del_cat": "🗑 Удалить категорию",
            "adm_add_prod": "🍔 Добавить товар",
            "adm_del_prod": "❌ Удалить товар",
            "adm_edit_prod": "✏️ Редактировать товар",
            "adm_users": "👥 Пользователи",
            "adm_stats": "📊 Статистика",
            "adm_comments": "💬 Отзывы",
            "adm_broadcast": "📢 Рассылка",
            "adm_exit": "🔙 Пользовательское меню"
        }
    }

    # Xabar matnlari
    MESSAGES = {
        "welcome": {1: "Xush kelibsiz! 👋", 2: "Добро пожаловать! 👋"},
        "choose_lang": {1: "Tilni tanlang 🌐", 2: "Выберите язык 🌐"},
        "lang_warning": {1: "Iltimos tilni tanlang!", 2: "Пожалуйста, выберите язык!"},
        "ask_name": {1: "✏️ Ismingizni kiriting:", 2: "✏️ Введите ваше имя:"},
        "ask_surname": {1: "✏️ Familiyangizni kiriting:", 2: "✏️ Введите фамилию:"},
        "ask_phone": {1: "📱 Telefon raqamingizni yuboring:", 2: "📱 Отправьте номер телефона:"},
        "phone_btn": {1: "📱 Raqamni yuborish", 2: "📱 Отправить номер"},
        "main_menu": {1: "🏠 Asosiy menyu", 2: "🏠 Главное меню"},
        "choose_category": {1: "📂 Katalogni tanlang:", 2: "📂 Выберите каталог:"},
        "price": {1: "💰 Narx: ", 2: "💰 Цена: "},
        "description": {1: "\n📋 Tarkibi: ", 2: "\n📋 Состав: "},
        "added_to_cart": {1: "✅ Savatchaga qo'shildi!", 2: "✅ Добавлено в корзину!"},
        "cart_empty": {1: "🛒 Savatcha bo'sh", 2: "🛒 Корзина пуста"},
        "cart_header": {1: "🛒 Savatcha:", 2: "🛒 Корзина:"},
        "total_price": {1: "\n💵 Jami: {v} so'm", 2: "\n💵 Итого: {v} сум"},
        "choose_order_type": {1: "📦 Buyurtma turini tanlang:", 2: "📦 Выберите тип заказа:"},
        "ask_address": {1: "📍 Manzilingizni yozing (ko'cha, uy):", 2: "📍 Введите адрес (улица, дом):"},
        "order_success": {1: "✅ Buyurtmangiz qabul qilindi!\n📞 Tez orada bog'lanamiz. 🙏",
                          2: "✅ Ваш заказ принят!\n📞 Скоро свяжемся с вами. 🙏"},
        "order_empty": {1: "❌ Savatcha bo'sh!", 2: "❌ Корзина пуста!"},
        "no_orders": {1: "📭 Hali buyurtma bermadingiz.", 2: "📭 У вас пока нет заказов."},
        "orders_header": {1: "📦 Buyurtmalarim:\n", 2: "📦 Мои заказы:\n"},
        "ask_comment": {1: "✍️ Fikringizni yozing:", 2: "✍️ Напишите ваш отзыв:"},
        "comment_success": {1: "🙏 Fikringiz uchun rahmat!", 2: "🙏 Спасибо за отзыв!"},
        "settings_menu": {1: "⚙️ Sozlamalar\nHozirgi til: 🇺🇿 O'zbek\nTilni o'zgartirish:",
                          2: "⚙️ Настройки\nТекущий язык: 🇷🇺 Русский\nСменить язык:"},
        "lang_changed": {1: "✅ Til o'zgartirildi! 🇺🇿", 2: "✅ Язык изменён! 🇷🇺"},
        "closed": {1: f"⏰ Bot hozir yopiq.\nIsh vaqti: {WORK_START}:00–{WORK_END}:00",
                   2: f"⏰ Бот сейчас закрыт.\nЧасы работы: {WORK_START}:00–{WORK_END}:00"},
        "work_info": {1: f"🟢 Hozir ochiq\n🕐 Ish vaqti: {WORK_START}:00–{WORK_END}:00\n📞 {CONTACT}\n🌐 {WEBSITE}",
                      2: f"🟢 Сейчас открыто\n🕐 Часы работы: {WORK_START}:00–{WORK_END}:00\n📞 {CONTACT}\n🌐 {WEBSITE}"},
        "work_closed": {1: f"🔴 Hozir yopiq\n🕐 Ish vaqti: {WORK_START}:00–{WORK_END}:00\n📞 {CONTACT}",
                        2: f"🔴 Сейчас закрыто\n🕐 Часы работы: {WORK_START}:00–{WORK_END}:00\n📞 {CONTACT}"},
        "operator_info": {1: f"📞 Operator:\n{CONTACT}\n\nTelegram: @evos_support",
                          2: f"📞 Оператор:\n{CONTACT}\n\nTelegram: @evos_support"},
        "ask_rating": {1: "⭐️ Mahsulotni baholang:", 2: "⭐️ Оцените товар:"},
        "rating_success": {1: "🙏 Bahongiz uchun rahmat!", 2: "🙏 Спасибо за оценку!"},
        "press_button": {1: "Menyu tugmalaridan birini bosing!", 2: "Нажмите одну из кнопок меню!"},
        "no_products": {1: "Bu kategoriyada mahsulot yo'q.", 2: "В этой категории нет товаров."},
        "choose_quantity": {1: "Miqdorni tanlang 👇", 2: "Выберите количество 👇"},
        "adm_welcome": "👑 Admin panel:",
        "adm_no_access": "⛔ Ruxsat yo'q!",
        "adm_cat_ask": "Yangi kategoriya O'zbekcha nomi:\n\n💡 Asosiy kategoriya: oddiy yozing\n💡 Ichki kategoriya: '5:Nomi' (5 — parent ID)",
        "adm_cat_ru": "Kategoriya Ruscha nomi:",
        "adm_cat_ok": "✅ Kategoriya qo'shildi: ",
        "adm_prod_cat": "Qaysi kategoriyaga? ID kiriting:\n\n",
        "adm_prod_uz": "Mahsulot nomi (O'zbekcha):",
        "adm_prod_ru": "Mahsulot nomi (Ruscha):",
        "adm_prod_desc_uz": "Tarkibi/tavsif (O'zbekcha):",
        "adm_prod_desc_ru": "Tarkibi/tavsif (Ruscha):",
        "adm_prod_price": "Narxi (faqat raqam, masalan 25000):",
        "adm_prod_img": "Rasm yuboring (o'tkazib yuborish uchun 'yoq' yozing):",
        "adm_prod_ok": "✅ Mahsulot qo'shildi! ID: #",
        "adm_del_prod": "O'chirilsin mahsulot ID sini yozing:\n\n",
        "adm_del_cat": "O'chirilsin kategoriya ID sini yozing:\n\n",
        "adm_edit_sel": "Tahrirlash uchun mahsulot ID sini yozing:\n\n",
        "adm_edit_what": "Nimani tahrirlash?",
        "adm_edit_val": "Yangi qiymatni kiriting:",
        "adm_edit_ok": "✅ Tahrirlandi!",
        "adm_bcast_ask": "📢 Barcha foydalanuvchilarga yuborilsin:\nXabaringizni yozing:",
        "adm_bcast_ok": "📢 Xabar yuborildi!\n✅ Muvaffaqiyatli: {ok}\n❌ Xato: {fail}",
        "adm_no_orders": "Buyurtmalar yo'q.",
        "adm_no_users": "Foydalanuvchilar yo'q.",
        "adm_no_products": "Mahsulotlar yo'q.",
        "adm_no_cats": "Kategoriyalar yo'q.",
        "adm_no_comments": "Fikrlar yo'q.",
        "adm_not_found": "❌ Topilmadi!",
        "adm_deleted": "✅ O'chirildi: "
    }


# Buyurtma holatlari
ORDER_STATUS = {
    "pending": {1: "⏳ Kutilmoqda", 2: "⏳ Ожидает"},
    "confirmed": {1: "✅ Tasdiqlandi", 2: "✅ Подтверждён"},
    "cooking": {1: "👨‍🍳 Tayyorlanmoqda", 2: "👨‍🍳 Готовится"},
    "delivering": {1: "🚗 Yetkazilmoqda", 2: "🚗 Доставляется"},
    "delivered": {1: "✅ Yetkazildi", 2: "✅ Доставлен"},
    "cancelled": {1: "❌ Bekor qilindi", 2: "❌ Отменён"}
}

# Tahrirlash maydonlari
EDIT_FIELDS = {
    "name_uz": "Nomi (uz)",
    "name_ru": "Nomi (ru)",
    "description_uz": "Tavsif (uz)",
    "description_ru": "Tavsif (ru)",
    "price": "Narx"
}


# ══════════════════════════════════════════════════════════════
#  MA'LUMOTLAR BAZASI
# ══════════════════════════════════════════════════════════════
class Database:
    """Ma'lumotlar bazasi bilan ishlash klassi"""

    def __init__(self):
        self._init_database()

    def get_connection(self):
        """Database ulanishini olish"""
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        """Jadvallarni yaratish"""
        conn = self.get_connection()
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            chat_id      INTEGER PRIMARY KEY,
            lang_id      INTEGER DEFAULT 1,
            first_name   TEXT,
            last_name    TEXT,
            phone_number TEXT,
            created_at   TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS categories(
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name_uz   TEXT NOT NULL,
            name_ru   TEXT NOT NULL,
            parent_id INTEGER,
            FOREIGN KEY(parent_id) REFERENCES categories(id)
        );

        CREATE TABLE IF NOT EXISTS products(
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            name_uz        TEXT NOT NULL,
            name_ru        TEXT NOT NULL,
            description_uz TEXT,
            description_ru TEXT,
            price          REAL NOT NULL,
            image          TEXT,
            category_id    INTEGER NOT NULL,
            active         INTEGER DEFAULT 1,
            FOREIGN KEY(category_id) REFERENCES categories(id)
        );

        CREATE TABLE IF NOT EXISTS orders(
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            product_id  INTEGER NOT NULL,
            quantity    INTEGER DEFAULT 1,
            total_price REAL NOT NULL,
            status      TEXT DEFAULT 'pending',
            order_type  TEXT DEFAULT 'delivery',
            address     TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY(user_id)    REFERENCES users(chat_id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS comments(
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER,
            text       TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY(user_id) REFERENCES users(chat_id)
        );

        CREATE TABLE IF NOT EXISTS ratings(
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER,
            product_id INTEGER,
            score      INTEGER,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            UNIQUE(user_id, product_id),
            FOREIGN KEY(user_id)    REFERENCES users(chat_id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        );
        """)
        conn.commit()
        conn.close()

    def execute_one(self, sql: str, params: tuple = ()) -> Optional[Dict]:
        """Bitta qator qaytaradigan so'rov"""
        conn = self.get_connection()
        result = conn.execute(sql, params).fetchone()
        conn.close()
        return dict(result) if result else None

    def execute_many(self, sql: str, params: tuple = ()) -> List[Dict]:
        """Ko'p qator qaytaradigan so'rov"""
        conn = self.get_connection()
        rows = conn.execute(sql, params).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def execute(self, sql: str, params: tuple = ()) -> int:
        """Ma'lumot o'zgartirish so'rovi"""
        conn = self.get_connection()
        cursor = conn.execute(sql, params)
        last_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return last_id

    # ─── Foydalanuvchilar ────────────────────────────────────
    def get_user(self, chat_id: int) -> Optional[Dict]:
        """Foydalanuvchini olish"""
        return self.execute_one("SELECT * FROM users WHERE chat_id = ?", (chat_id,))

    def create_user(self, chat_id: int):
        """Yangi foydalanuvchi yaratish"""
        self.execute("INSERT OR IGNORE INTO users (chat_id) VALUES (?)", (chat_id,))

    def update_user(self, chat_id: int, field: str, value: Any):
        """Foydalanuvchi ma'lumotini yangilash"""
        self.execute(f"UPDATE users SET {field} = ? WHERE chat_id = ?", (value, chat_id))

    def get_all_users(self) -> List[Dict]:
        """Barcha foydalanuvchilarni olish"""
        return self.execute_many(
            "SELECT * FROM users WHERE phone_number IS NOT NULL ORDER BY chat_id"
        )

    # ─── Kategoriyalar ───────────────────────────────────────
    def get_categories(self, parent_id: int = None) -> List[Dict]:
        """Kategoriyalarni olish"""
        if parent_id is None:
            return self.execute_many(
                "SELECT * FROM categories WHERE parent_id IS NULL ORDER BY id"
            )
        return self.execute_many(
            "SELECT * FROM categories WHERE parent_id = ? ORDER BY id", (parent_id,)
        )

    def get_category(self, cat_id: int) -> Optional[Dict]:
        """Kategoriya ma'lumotini olish"""
        return self.execute_one("SELECT * FROM categories WHERE id = ?", (cat_id,))

    def get_all_categories(self) -> List[Dict]:
        """Barcha kategoriyalarni olish"""
        return self.execute_many("SELECT * FROM categories ORDER BY id")

    def add_category(self, name_uz: str, name_ru: str, parent_id: int = None) -> int:
        """Yangi kategoriya qo'shish"""
        return self.execute(
            "INSERT INTO categories (name_uz, name_ru, parent_id) VALUES (?, ?, ?)",
            (name_uz, name_ru, parent_id)
        )

    def delete_category(self, cat_id: int):
        """Kategoriyani o'chirish"""
        self.execute("DELETE FROM categories WHERE id = ?", (cat_id,))

    # ─── Mahsulotlar ─────────────────────────────────────────
    def get_products(self, category_id: int) -> List[Dict]:
        """Kategoriyadagi mahsulotlarni olish"""
        return self.execute_many(
            "SELECT * FROM products WHERE category_id = ? AND active = 1 ORDER BY id",
            (category_id,)
        )

    def get_product(self, product_id: int) -> Optional[Dict]:
        """Mahsulot ma'lumotini olish"""
        return self.execute_one("SELECT * FROM products WHERE id = ?", (product_id,))

    def get_all_products(self) -> List[Dict]:
        """Barcha mahsulotlarni olish"""
        return self.execute_many("""
            SELECT p.*, c.name_uz as category_name
            FROM products p
            JOIN categories c ON p.category_id = c.id
            WHERE p.active = 1
            ORDER BY p.category_id, p.id
        """)

    def add_product(self, name_uz: str, name_ru: str, desc_uz: str, desc_ru: str,
                    price: float, category_id: int, image: str = None) -> int:
        """Yangi mahsulot qo'shish"""
        return self.execute("""
            INSERT INTO products (name_uz, name_ru, description_uz, description_ru, 
                                 price, category_id, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name_uz, name_ru, desc_uz, desc_ru, price, category_id, image))

    def delete_product(self, product_id: int):
        """Mahsulotni o'chirish (faqat aktiv emas qilish)"""
        self.execute("UPDATE products SET active = 0 WHERE id = ?", (product_id,))

    def update_product(self, product_id: int, field: str, value: Any):
        """Mahsulot ma'lumotini yangilash"""
        self.execute(f"UPDATE products SET {field} = ? WHERE id = ?", (value, product_id))

    # ─── Buyurtmalar ─────────────────────────────────────────
    def add_order(self, user_id: int, product_id: int, quantity: int,
                  total_price: float, order_type: str, address: str) -> int:
        """Yangi buyurtma qo'shish"""
        return self.execute("""
            INSERT INTO orders (user_id, product_id, quantity, total_price, order_type, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, product_id, quantity, total_price, order_type, address))

    def get_user_orders(self, user_id: int) -> List[Dict]:
        """Foydalanuvchi buyurtmalarini olish"""
        return self.execute_many("""
            SELECT o.*, p.name_uz, p.name_ru
            FROM orders o
            JOIN products p ON o.product_id = p.id
            WHERE o.user_id = ?
            ORDER BY o.id DESC
            LIMIT 20
        """, (user_id,))

    def get_all_orders(self, limit: int = 30) -> List[Dict]:
        """Barcha buyurtmalarni olish"""
        return self.execute_many("""
            SELECT o.*, p.name_uz, p.name_ru,
                   u.first_name, u.last_name, u.phone_number
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users u ON o.user_id = u.chat_id
            ORDER BY o.id DESC
            LIMIT ?
        """, (limit,))

    def update_order_status(self, order_id: int, status: str):
        """Buyurtma holatini yangilash"""
        self.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))

    def get_order(self, order_id: int) -> Optional[Dict]:
        """Buyurtma ma'lumotini olish"""
        return self.execute_one("SELECT * FROM orders WHERE id = ?", (order_id,))

    # ─── Statistika ──────────────────────────────────────────
    def get_statistics(self) -> Dict:
        """Statistika ma'lumotlarini olish"""
        today = datetime.now().strftime("%Y-%m-%d")
        return {
            "users": self.execute_one("SELECT COUNT(*) as count FROM users")["count"],
            "orders_all": self.execute_one("SELECT COUNT(*) as count FROM orders")["count"],
            "orders_today": self.execute_one(
                "SELECT COUNT(*) as count FROM orders WHERE created_at LIKE ?",
                (f"{today}%",)
            )["count"],
            "revenue_all": self.execute_one(
                "SELECT COALESCE(SUM(total_price), 0) as total FROM orders WHERE status != 'cancelled'"
            )["total"],
            "revenue_today": self.execute_one(
                "SELECT COALESCE(SUM(total_price), 0) as total FROM orders "
                "WHERE status != 'cancelled' AND created_at LIKE ?",
                (f"{today}%",)
            )["total"],
            "pending": self.execute_one(
                "SELECT COUNT(*) as count FROM orders WHERE status = 'pending'"
            )["count"]
        }

    # ─── Reytinglar ──────────────────────────────────────────
    def add_rating(self, user_id: int, product_id: int, score: int):
        """Reyting qo'shish yoki yangilash"""
        self.execute(
            "INSERT OR REPLACE INTO ratings (user_id, product_id, score) VALUES (?, ?, ?)",
            (user_id, product_id, score)
        )

    def get_average_rating(self, product_id: int) -> Optional[float]:
        """Mahsulotning o'rtacha reytingini olish"""
        result = self.execute_one(
            "SELECT AVG(score) as avg_score FROM ratings WHERE product_id = ?",
            (product_id,)
        )
        return round(result["avg_score"], 1) if result and result["avg_score"] else None

    # ─── Fikrlar ─────────────────────────────────────────────
    def add_comment(self, user_id: int, text: str):
        """Fikr qo'shish"""
        self.execute("INSERT INTO comments (user_id, text) VALUES (?, ?)", (user_id, text))

    def get_all_comments(self, limit: int = 20) -> List[Dict]:
        """Barcha fikrlarni olish"""
        return self.execute_many("""
            SELECT c.*, u.first_name, u.last_name
            FROM comments c
            JOIN users u ON c.user_id = u.chat_id
            ORDER BY c.id DESC
            LIMIT ?
        """, (limit,))


db = Database()


# ══════════════════════════════════════════════════════════════
#  YORDAMCHI FUNKSIYALAR
# ══════════════════════════════════════════════════════════════
def is_admin(user_id: int) -> bool:
    """Admin ekanligini tekshirish"""
    return user_id in ADMIN_IDS


def get_lang_key(lang_id: int) -> str:
    """Til ID bo'yicha kalit olish"""
    return "uz" if lang_id == 1 else "ru"


def is_work_open() -> bool:
    """Ish vaqti ekanligini tekshirish"""
    hour = datetime.now().hour
    return WORK_START <= hour < WORK_END


def get_cart_text(context: ContextTypes.DEFAULT_TYPE, lang_id: int) -> str:
    """Savatcha matnini olish"""
    cart = context.user_data.get("cart", [])
    if not cart:
        return Texts.MESSAGES["cart_empty"][lang_id]

    lang_key = get_lang_key(lang_id)
    lines = [Texts.MESSAGES["cart_header"][lang_id]]

    for item in cart:
        name = item[f"name_{lang_key}"]
        price = item["price"]
        qty = item["qty"]
        total = price * qty
        lines.append(f"• {name} x{qty} = {total:,.0f} so'm")

    total_price = sum(item["price"] * item["qty"] for item in cart)
    lines.append(Texts.MESSAGES["total_price"][lang_id].format(v=f"{total_price:,.0f}"))

    return "\n".join(lines)


def add_to_cart(context: ContextTypes.DEFAULT_TYPE, product: Dict, quantity: int):
    """Mahsulotni savatchaga qo'shish"""
    cart = context.user_data.setdefault("cart", [])

    for item in cart:
        if item["id"] == product["id"]:
            item["qty"] += quantity
            return

    cart.append({
        "id": product["id"],
        "name_uz": product["name_uz"],
        "name_ru": product["name_ru"],
        "price": product["price"],
        "qty": quantity
    })


def clear_cart(context: ContextTypes.DEFAULT_TYPE):
    """Savatchani tozalash"""
    context.user_data["cart"] = []


def get_cart_total(context: ContextTypes.DEFAULT_TYPE) -> float:
    """Savatcha jami narxini olish"""
    return sum(item["price"] * item["qty"] for item in context.user_data.get("cart", []))


def format_categories_list() -> str:
    """Kategoriyalar ro'yxatini formatlash"""
    categories = db.get_all_categories()
    if not categories:
        return Texts.MESSAGES["adm_no_cats"]

    lines = ["Kategoriyalar:\n"]
    for cat in categories:
        parent = f" (parent: #{cat['parent_id']})" if cat["parent_id"] else " (asosiy)"
        lines.append(f"  #{cat['id']} — {cat['name_uz']}{parent}")
    return "\n".join(lines)


def format_products_list() -> str:
    """Mahsulotlar ro'yxatini formatlash"""
    products = db.get_all_products()
    if not products:
        return Texts.MESSAGES["adm_no_products"]

    lines = ["Mahsulotlar:\n"]
    for prod in products:
        lines.append(f"  #{prod['id']} — {prod['name_uz']} | {prod['price']:,.0f} so'm | [{prod['category_name']}]")
    return "\n".join(lines)


# ══════════════════════════════════════════════════════════════
#  KLAVIATURALAR
# ══════════════════════════════════════════════════════════════
def get_main_keyboard(lang_id: int) -> ReplyKeyboardMarkup:
    """Asosiy menyu klaviaturasi"""
    buttons = Texts.BUTTONS[get_lang_key(lang_id)]
    return ReplyKeyboardMarkup([
        [KeyboardButton(buttons["order"])],
        [KeyboardButton(buttons["myorders"]), KeyboardButton(buttons["family"])],
        [KeyboardButton(buttons["comment"]), KeyboardButton(buttons["settings"])],
        [KeyboardButton(buttons["worktime"]), KeyboardButton(buttons["operator"])]
    ], resize_keyboard=True)


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Admin menyu klaviaturasi"""
    buttons = Texts.BUTTONS["uz"]
    return ReplyKeyboardMarkup([
        [buttons["adm_orders"], buttons["adm_add_cat"]],
        [buttons["adm_del_cat"], buttons["adm_add_prod"]],
        [buttons["adm_del_prod"], buttons["adm_edit_prod"]],
        [buttons["adm_users"], buttons["adm_stats"]],
        [buttons["adm_comments"], buttons["adm_broadcast"]],
        [buttons["adm_exit"]]
    ], resize_keyboard=True)


def get_category_keyboard(categories: List[Dict], lang_id: int,
                          back_callback: str = "cat_root") -> InlineKeyboardMarkup:
    """Kategoriyalar uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    rows = []
    row = []

    for i, cat in enumerate(categories):
        row.append(InlineKeyboardButton(
            cat[f"name_{lang_key}"],
            callback_data=f"cat_{cat['id']}"
        ))
        if len(row) == 2 or i == len(categories) - 1:
            rows.append(row)
            row = []

    rows.append([InlineKeyboardButton(buttons["back"], callback_data=back_callback)])
    return InlineKeyboardMarkup(rows)


def get_product_keyboard(products: List[Dict], lang_id: int, back_callback: str) -> InlineKeyboardMarkup:
    """Mahsulotlar uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    rows = []
    row = []

    for i, prod in enumerate(products):
        avg_rating = db.get_average_rating(prod["id"])
        name = prod[f"name_{lang_key}"]
        if avg_rating:
            name += f" ⭐{avg_rating}"

        row.append(InlineKeyboardButton(name, callback_data=f"prod_{prod['id']}"))
        if len(row) == 2 or i == len(products) - 1:
            rows.append(row)
            row = []

    rows.append([InlineKeyboardButton(buttons["back"], callback_data=back_callback)])
    return InlineKeyboardMarkup(rows)


def get_quantity_keyboard(product_id: int, lang_id: int) -> InlineKeyboardMarkup:
    """Miqdor tanlash uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    rows = []
    for trio in [(1, 2, 3), (4, 5, 6), (7, 8, 9)]:
        rows.append([
            InlineKeyboardButton(f"{n}️⃣", callback_data=f"qty_{product_id}_{n}")
            for n in trio
        ])

    rows.append([InlineKeyboardButton(buttons["back"], callback_data=f"prod_back_{product_id}")])
    return InlineKeyboardMarkup(rows)


def get_cart_keyboard(lang_id: int) -> InlineKeyboardMarkup:
    """Savatcha uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(buttons["confirm"], callback_data="cart_confirm")],
        [InlineKeyboardButton(buttons["clrcart"], callback_data="cart_clear")],
        [InlineKeyboardButton(buttons["mainmenu"], callback_data="cart_menu")]
    ])


def get_order_type_keyboard(lang_id: int) -> InlineKeyboardMarkup:
    """Buyurtma turi uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(buttons["delivery"], callback_data="otype_delivery"),
         InlineKeyboardButton(buttons["takeaway"], callback_data="otype_takeaway")],
        [InlineKeyboardButton(buttons["back"], callback_data="cart_show")]
    ])


def get_rating_keyboard(product_id: int) -> InlineKeyboardMarkup:
    """Reyting uchun inline klaviatura"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{'⭐' * i}", callback_data=f"rate_{product_id}_{i}")]
        for i in range(1, 6)
    ])


def get_settings_keyboard(lang_id: int) -> InlineKeyboardMarkup:
    """Sozlamalar uchun inline klaviatura"""
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]
    other_lang = 2 if lang_id == 1 else 1
    other_name = "🇷🇺 Русский" if lang_id == 1 else "🇺🇿 O'zbek"

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(other_name, callback_data=f"set_lang_{other_lang}")],
        [InlineKeyboardButton(buttons["mainmenu"], callback_data="set_menu")]
    ])


def get_order_status_keyboard(order_id: int) -> InlineKeyboardMarkup:
    """Buyurtma holati uchun inline klaviatura (admin uchun)"""
    statuses = [
        ("✅ Tasdiqlash", "confirmed"),
        ("👨‍🍳 Tayyorlanmoqda", "cooking"),
        ("🚗 Yo'lda", "delivering"),
        ("✅ Yetkazildi", "delivered"),
        ("❌ Bekor", "cancelled")
    ]

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(name, callback_data=f"ostatus_{order_id}_{status}")]
        for name, status in statuses
    ])


def get_edit_fields_keyboard(product_id: int) -> InlineKeyboardMarkup:
    """Tahrirlash maydonlari uchun inline klaviatura"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(label, callback_data=f"editfield_{product_id}_{field}")]
        for field, label in EDIT_FIELDS.items()
    ])


# ══════════════════════════════════════════════════════════════
#  BUYURTMANI SAQLASH
# ══════════════════════════════════════════════════════════════
async def save_order(context: ContextTypes.DEFAULT_TYPE, user_id: int, user: Dict,
                     lang_id: int, order_type: str, address: str = "") -> Optional[int]:
    """Buyurtmani saqlash va adminga xabar yuborish"""
    cart = context.user_data.get("cart", [])
    if not cart:
        return None

    total_price = get_cart_total(context)
    lang_key = get_lang_key(lang_id)

    # Buyurtmani saqlash
    for item in cart:
        db.add_order(
            user_id=user_id,
            product_id=item["id"],
            quantity=item["qty"],
            total_price=item["price"] * item["qty"],
            order_type=order_type,
            address=address
        )

    # Adminga xabar yuborish
    order_items = "\n".join(
        f"• {item[f'name_{lang_key}']} x{item['qty']} = {item['price'] * item['qty']:,.0f} so'm"
        for item in cart
    )

    order_type_text = "🚗 Yetkazib berish" if order_type == "delivery" else "🏃 Olib ketish"
    address_text = f"\n📍 Manzil: {address}" if address else ""

    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                admin_id,
                f"🛒 *Yangi buyurtma!*\n"
                f"👤 {user['first_name']} {user['last_name']}\n"
                f"📞 {user['phone_number']}  |  🆔 {user_id}\n"
                f"{order_type_text}{address_text}\n\n"
                f"{order_items}\n\n"
                f"💵 Jami: {total_price:,.0f} so'm",
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception as e:
            logger.error(f"Admin xabar yuborishda xatolik: {e}")

    last_product_id = cart[-1]["id"] if cart else None
    clear_cart(context)
    context.user_data.pop("order_type", None)
    context.user_data.pop("address", None)

    return last_product_id


# ══════════════════════════════════════════════════════════════
#  RO'YXATDAN O'TISH
# ══════════════════════════════════════════════════════════════
async def check_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi ro'yxatdan o'tganligini tekshirish"""
    user_id = update.effective_user.id
    user = db.get_user(user_id)

    if not user:
        db.create_user(user_id)
        user = db.get_user(user_id)

    lang_id = user.get("lang_id") or 1

    # Til tanlanmagan
    if not user["lang_id"]:
        keyboard = [[KeyboardButton(Texts.BUTTONS["uz"]["uz_btn"]),
                     KeyboardButton(Texts.BUTTONS["ru"]["ru_btn"])]]
        await update.message.reply_text(Texts.MESSAGES["welcome"][lang_id])
        await update.message.reply_text(
            Texts.MESSAGES["choose_lang"][lang_id],
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        context.user_data["state"] = State.REG

    # Ism kiritilmagan
    elif not user["first_name"]:
        await update.message.reply_text(
            Texts.MESSAGES["ask_name"][lang_id],
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data["state"] = State.REG

    # Familiya kiritilmagan
    elif not user["last_name"]:
        await update.message.reply_text(
            Texts.MESSAGES["ask_surname"][lang_id],
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data["state"] = State.REG

    # Telefon raqam kiritilmagan
    elif not user["phone_number"]:
        keyboard = [[KeyboardButton(Texts.MESSAGES["phone_btn"][lang_id],
                                    request_contact=True)]]
        await update.message.reply_text(
            Texts.MESSAGES["ask_phone"][lang_id],
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        context.user_data["state"] = State.REG

    # To'liq ro'yxatdan o'tgan
    else:
        await update.message.reply_text(
            Texts.MESSAGES["main_menu"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        context.user_data["state"] = State.MENU


# ══════════════════════════════════════════════════════════════
#  HANDLERLAR
# ══════════════════════════════════════════════════════════════
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/start buyrug'i handleri"""
    user_id = update.effective_user.id
    user = db.get_user(user_id)

    # Admin panelga kirish
    if is_admin(user_id) and user and user.get("phone_number"):
        await update.message.reply_text(
            Texts.MESSAGES["adm_welcome"],
            reply_markup=get_admin_keyboard()
        )
        context.user_data["state"] = State.ADM_MENU
        return

    await check_registration(update, context)


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/admin buyrug'i handleri"""
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text(Texts.MESSAGES["adm_no_access"])
        return

    user = db.get_user(user_id)
    if not user or not user.get("phone_number"):
        await check_registration(update, context)
        return

    await update.message.reply_text(
        Texts.MESSAGES["adm_welcome"],
        reply_markup=get_admin_keyboard()
    )
    context.user_data["state"] = State.ADM_MENU


async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kontakt handleri"""
    if update.message.contact:
        db.update_user(
            update.message.from_user.id,
            "phone_number",
            update.message.contact.phone_number
        )
        await check_registration(update, context)


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Rasm handleri (admin mahsulot rasmi)"""
    user_id = update.effective_user.id
    state = context.user_data.get("state")

    if not is_admin(user_id) or state != State.ADM_PROD_IMG:
        return

    file_id = update.message.photo[-1].file_id
    context.user_data["product_image"] = file_id
    await finish_add_product(update, context)


async def finish_add_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mahsulot qo'shishni yakunlash"""
    data = context.user_data

    product_id = db.add_product(
        name_uz=data.get("product_name_uz"),
        name_ru=data.get("product_name_ru"),
        desc_uz=data.get("product_desc_uz"),
        desc_ru=data.get("product_desc_ru"),
        price=data.get("product_price"),
        category_id=data.get("product_category"),
        image=data.get("product_image")
    )

    await update.message.reply_text(
        f"{Texts.MESSAGES['adm_prod_ok']}{product_id}",
        reply_markup=get_admin_keyboard()
    )

    # Tozalash
    for key in ["product_name_uz", "product_name_ru", "product_desc_uz",
                "product_desc_ru", "product_price", "product_category", "product_image"]:
        context.user_data.pop(key, None)

    context.user_data["state"] = State.ADM_MENU


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Matnli xabarlar handleri"""
    message = update.message
    user_id = message.from_user.id
    user = db.get_user(user_id)
    state = context.user_data.get("state", State.REG)

    if not user or not user.get("phone_number"):
        await check_registration(update, context)
        return

    lang_id = user["lang_id"] or 1
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    # ─── ADMIN MENYU ──────────────────────────────────────────
    if is_admin(user_id) and state == State.ADM_MENU:
        await handle_admin_menu(update, context, message.text, user_id, lang_id)
        return

    if is_admin(user_id) and state not in [State.MENU, State.COMMENT, State.ADDRESS, State.REG]:
        await handle_admin_input(update, context, message.text, user_id, state, lang_id)
        return

    # ─── RO'YXATDAN O'TISH ────────────────────────────────────
    if state == State.REG:
        if not user["lang_id"]:
            if message.text == buttons["uz_btn"]:
                db.update_user(user_id, "lang_id", 1)
                await check_registration(update, context)
            elif message.text == buttons["ru_btn"]:
                db.update_user(user_id, "lang_id", 2)
                await check_registration(update, context)
            else:
                await message.reply_text(Texts.MESSAGES["lang_warning"][lang_id])

        elif not user["first_name"]:
            db.update_user(user_id, "first_name", message.text)
            await check_registration(update, context)

        elif not user["last_name"]:
            db.update_user(user_id, "last_name", message.text)
            await check_registration(update, context)

        elif not user["phone_number"]:
            keyboard = [[KeyboardButton(Texts.MESSAGES["phone_btn"][lang_id],
                                        request_contact=True)]]
            await message.reply_text(
                Texts.MESSAGES["ask_phone"][lang_id],
                reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            )

        else:
            await check_registration(update, context)
        return

    # ─── FIKR ─────────────────────────────────────────────────
    if state == State.COMMENT:
        db.add_comment(user_id, message.text)

        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(
                    admin_id,
                    f"💬 *Yangi fikr!*\n"
                    f"👤 {user['first_name']} {user['last_name']}\n"
                    f"📞 {user['phone_number']}\n\n{message.text}",
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Admin xabar yuborishda xatolik: {e}")

        await message.reply_text(
            Texts.MESSAGES["comment_success"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        context.user_data["state"] = State.MENU
        return

    # ─── MANZIL ───────────────────────────────────────────────
    if state == State.ADDRESS:
        context.user_data["address"] = message.text
        order_type = context.user_data.get("order_type", "delivery")

        last_product = await save_order(
            context, user_id, user, lang_id, order_type, message.text
        )

        await message.reply_text(
            Texts.MESSAGES["order_success"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        context.user_data["state"] = State.MENU

        if last_product:
            await message.reply_text(
                Texts.MESSAGES["ask_rating"][lang_id],
                reply_markup=get_rating_keyboard(last_product)
            )
        return

    # ─── ASOSIY MENYU ─────────────────────────────────────────
    if state == State.MENU:
        if message.text == buttons["order"]:
            if not is_work_open():
                await message.reply_text(
                    Texts.MESSAGES["closed"][lang_id],
                    reply_markup=get_main_keyboard(lang_id)
                )
                return

            categories = db.get_categories()
            if categories:
                await message.reply_text(
                    Texts.MESSAGES["choose_category"][lang_id],
                    reply_markup=get_category_keyboard(categories, lang_id)
                )
            else:
                await message.reply_text(Texts.MESSAGES["no_products"][lang_id])

        elif message.text == buttons["myorders"]:
            orders = db.get_user_orders(user_id)
            if not orders:
                await message.reply_text(Texts.MESSAGES["no_orders"][lang_id])
                return

            lines = [Texts.MESSAGES["orders_header"][lang_id]]
            for order in orders:
                status = ORDER_STATUS.get(order["status"], {}).get(lang_id, order["status"])
                order_icon = "🚗" if order["order_type"] == "delivery" else "🏃"
                product_name = order[f"name_{lang_key}"]

                lines.append(
                    f"#{order['id']} {order_icon} {product_name} x{order['quantity']} "
                    f"| {order['total_price']:,.0f} so'm | {status}"
                )

            await message.reply_text("\n".join(lines))

        elif message.text == buttons["family"]:
            await message.reply_text(
                Texts.MESSAGES["family_text"][lang_id],
                parse_mode=ParseMode.MARKDOWN
            )

        elif message.text == buttons["comment"]:
            await message.reply_text(
                Texts.MESSAGES["ask_comment"][lang_id],
                reply_markup=ReplyKeyboardRemove()
            )
            context.user_data["state"] = State.COMMENT

        elif message.text == buttons["settings"]:
            await message.reply_text(
                Texts.MESSAGES["settings_menu"][lang_id],
                reply_markup=get_settings_keyboard(lang_id)
            )

        elif message.text == buttons["worktime"]:
            text = Texts.MESSAGES["work_info"][lang_id] if is_work_open() else Texts.MESSAGES["work_closed"][lang_id]
            await message.reply_text(text)

        elif message.text == buttons["operator"]:
            await message.reply_text(Texts.MESSAGES["operator_info"][lang_id])

        else:
            await message.reply_text(Texts.MESSAGES["press_button"][lang_id])

    else:
        await check_registration(update, context)


async def handle_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE,
                            text: str, user_id: int, lang_id: int):
    """Admin menyusini boshqarish"""
    buttons = Texts.BUTTONS["uz"]
    message = update.message

    if text == buttons["adm_orders"]:
        orders = db.get_all_orders()
        if not orders:
            await message.reply_text(Texts.MESSAGES["adm_no_orders"])
            return

        for order in orders[:10]:
            status = ORDER_STATUS.get(order["status"], {}).get(1, order["status"])
            order_icon = "🚗 Delivery" if order["order_type"] == "delivery" else "🏃 Takeaway"
            address = f"\n📍 {order['address']}" if order.get("address") else ""

            await message.reply_text(
                f"🆔 #{order['id']}  |  {order_icon}\n"
                f"👤 {order['first_name']} {order['last_name']}\n"
                f"📞 {order['phone_number']}  (chat: {order['user_id']})\n"
                f"🍔 {order['name_uz']} x{order['quantity']} = {order['total_price']:,.0f} so'm\n"
                f"📊 {status}{address}\n"
                f"🕐 {order['created_at']}",
                reply_markup=get_order_status_keyboard(order["id"])
            )

    elif text == buttons["adm_add_cat"]:
        await message.reply_text(
            format_categories_list() + "\n\n" + Texts.MESSAGES["adm_cat_ask"]
        )
        context.user_data["state"] = State.ADM_CAT_UZ

    elif text == buttons["adm_del_cat"]:
        await message.reply_text(
            format_categories_list() + "\n\n" + Texts.MESSAGES["adm_del_cat"]
        )
        context.user_data["state"] = State.ADM_DEL_CAT

    elif text == buttons["adm_add_prod"]:
        await message.reply_text(
            format_categories_list() + "\n\n" + Texts.MESSAGES["adm_prod_cat"]
        )
        context.user_data["state"] = State.ADM_PROD_CAT

    elif text == buttons["adm_del_prod"]:
        await message.reply_text(
            format_products_list() + "\n\n" + Texts.MESSAGES["adm_del_prod"]
        )
        context.user_data["state"] = State.ADM_DEL_PROD

    elif text == buttons["adm_edit_prod"]:
        await message.reply_text(
            format_products_list() + "\n\n" + Texts.MESSAGES["adm_edit_sel"]
        )
        context.user_data["state"] = State.ADM_EDIT_SEL

    elif text == buttons["adm_users"]:
        users = db.get_all_users()
        if not users:
            await message.reply_text(Texts.MESSAGES["adm_no_users"])
            return

        lines = [f"👥 Jami foydalanuvchilar: {len(users)}\n"]
        for user in users[:50]:
            lines.append(
                f"#{user['chat_id']} — {user['first_name']} {user['last_name']}"
                f" | {user['phone_number']}"
            )

        await message.reply_text("\n".join(lines))

    elif text == buttons["adm_stats"]:
        stats = db.get_statistics()
        await message.reply_text(
            f"📊 *Statistika*\n\n"
            f"👥 Foydalanuvchilar: {stats['users']}\n"
            f"📦 Jami buyurtmalar: {stats['orders_all']}\n"
            f"📦 Bugungi buyurtmalar: {stats['orders_today']}\n"
            f"⏳ Kutilayotgan: {stats['pending']}\n"
            f"💵 Jami tushum: {stats['revenue_all']:,.0f} so'm\n"
            f"💵 Bugungi tushum: {stats['revenue_today']:,.0f} so'm",
            parse_mode=ParseMode.MARKDOWN
        )

    elif text == buttons["adm_comments"]:
        comments = db.get_all_comments()
        if not comments:
            await message.reply_text(Texts.MESSAGES["adm_no_comments"])
            return

        for comment in comments:
            await message.reply_text(
                f"💬 {comment['first_name']} {comment['last_name']}\n"
                f"{comment['text']}\n🕐 {comment['created_at']}"
            )

    elif text == buttons["adm_broadcast"]:
        await message.reply_text(Texts.MESSAGES["adm_bcast_ask"])
        context.user_data["state"] = State.ADM_BROADCAST

    elif text == buttons["adm_exit"]:
        user = db.get_user(user_id)
        user_lang = user.get("lang_id") or 1
        await message.reply_text(
            Texts.MESSAGES["main_menu"][user_lang],
            reply_markup=get_main_keyboard(user_lang)
        )
        context.user_data["state"] = State.MENU

    else:
        await message.reply_text(
            Texts.MESSAGES["adm_welcome"],
            reply_markup=get_admin_keyboard()
        )


async def handle_admin_input(update: Update, context: ContextTypes.DEFAULT_TYPE,
                             text: str, user_id: int, state: str, lang_id: int):
    """Admin kiritish holatlarini boshqarish"""
    message = update.message

    # ─── Kategoriya qo'shish ──────────────────────────────────
    if state == State.ADM_CAT_UZ:
        if ":" in text:
            parent_id, name_uz = text.split(":", 1)
            context.user_data["cat_parent"] = int(parent_id.strip())
            context.user_data["cat_name_uz"] = name_uz.strip()
        else:
            context.user_data["cat_parent"] = None
            context.user_data["cat_name_uz"] = text.strip()

        await message.reply_text(Texts.MESSAGES["adm_cat_ru"])
        context.user_data["state"] = State.ADM_CAT_RU
        return

    if state == State.ADM_CAT_RU:
        name_uz = context.user_data.get("cat_name_uz", "")
        parent_id = context.user_data.get("cat_parent")

        cat_id = db.add_category(name_uz, text.strip(), parent_id)
        await message.reply_text(
            f"{Texts.MESSAGES['adm_cat_ok']}#{cat_id} {name_uz}",
            reply_markup=get_admin_keyboard()
        )
        context.user_data["state"] = State.ADM_MENU
        return

    # ─── Kategoriya o'chirish ─────────────────────────────────
    if state == State.ADM_DEL_CAT:
        try:
            cat_id = int(text.strip())
            category = db.get_category(cat_id)
            if category:
                db.delete_category(cat_id)
                await message.reply_text(
                    f"{Texts.MESSAGES['adm_deleted']}#{cat_id} {category['name_uz']}",
                    reply_markup=get_admin_keyboard()
                )
            else:
                await message.reply_text(Texts.MESSAGES["adm_not_found"])
        except ValueError:
            await message.reply_text("Faqat raqam kiriting!")

        context.user_data["state"] = State.ADM_MENU
        return

    # ─── Mahsulot qo'shish ────────────────────────────────────
    if state == State.ADM_PROD_CAT:
        try:
            context.user_data["product_category"] = int(text.strip())
            await message.reply_text(Texts.MESSAGES["adm_prod_uz"])
            context.user_data["state"] = State.ADM_PROD_UZ
        except ValueError:
            await message.reply_text("Faqat raqam kiriting!")
        return

    if state == State.ADM_PROD_UZ:
        context.user_data["product_name_uz"] = text.strip()
        await message.reply_text(Texts.MESSAGES["adm_prod_ru"])
        context.user_data["state"] = State.ADM_PROD_RU
        return

    if state == State.ADM_PROD_RU:
        context.user_data["product_name_ru"] = text.strip()
        await message.reply_text(Texts.MESSAGES["adm_prod_desc_uz"])
        context.user_data["state"] = State.ADM_PROD_DESC_UZ
        return

    if state == State.ADM_PROD_DESC_UZ:
        context.user_data["product_desc_uz"] = text.strip()
        await message.reply_text(Texts.MESSAGES["adm_prod_desc_ru"])
        context.user_data["state"] = State.ADM_PROD_DESC_RU
        return

    if state == State.ADM_PROD_DESC_RU:
        context.user_data["product_desc_ru"] = text.strip()
        await message.reply_text(Texts.MESSAGES["adm_prod_price"])
        context.user_data["state"] = State.ADM_PROD_PRICE
        return

    if state == State.ADM_PROD_PRICE:
        try:
            context.user_data["product_price"] = float(text.strip())
            await message.reply_text(Texts.MESSAGES["adm_prod_img"])
            context.user_data["state"] = State.ADM_PROD_IMG
        except ValueError:
            await message.reply_text("Faqat raqam kiriting!")
        return

    if state == State.ADM_PROD_IMG:
        image = None if text.strip().lower() in ("yoq", "нет", "-", "skip") else None
        context.user_data["product_image"] = image
        await finish_add_product(update, context)
        return

    # ─── Mahsulot o'chirish ───────────────────────────────────
    if state == State.ADM_DEL_PROD:
        try:
            product_id = int(text.strip())
            product = db.get_product(product_id)
            if product:
                db.delete_product(product_id)
                await message.reply_text(
                    f"{Texts.MESSAGES['adm_deleted']}#{product_id} {product['name_uz']}",
                    reply_markup=get_admin_keyboard()
                )
            else:
                await message.reply_text(Texts.MESSAGES["adm_not_found"])
        except ValueError:
            await message.reply_text("Faqat raqam kiriting!")

        context.user_data["state"] = State.ADM_MENU
        return

    # ─── Mahsulot tahrirlash ──────────────────────────────────
    if state == State.ADM_EDIT_SEL:
        try:
            product_id = int(text.strip())
            product = db.get_product(product_id)
            if product:
                context.user_data["edit_product_id"] = product_id
                await message.reply_text(
                    f"#{product_id} — {product['name_uz']} ({product['price']:,.0f} so'm)\n\n"
                    + Texts.MESSAGES["adm_edit_what"],
                    reply_markup=get_edit_fields_keyboard(product_id)
                )
                context.user_data["state"] = State.ADM_EDIT_VAL
            else:
                await message.reply_text(Texts.MESSAGES["adm_not_found"])
                context.user_data["state"] = State.ADM_MENU
        except ValueError:
            await message.reply_text("Faqat raqam kiriting!")
        return

    if state == State.ADM_EDIT_VAL:
        field = context.user_data.get("edit_field")
        product_id = context.user_data.get("edit_product_id")

        if field and product_id:
            value = float(text.strip()) if field == "price" else text.strip()
            db.update_product(product_id, field, value)
            await message.reply_text(
                Texts.MESSAGES["adm_edit_ok"],
                reply_markup=get_admin_keyboard()
            )

        context.user_data["state"] = State.ADM_MENU
        return

    # ─── Broadcast ────────────────────────────────────────────
    if state == State.ADM_BROADCAST:
        users = db.get_all_users()
        success = 0
        failed = 0

        for user in users:
            try:
                await context.bot.send_message(
                    user["chat_id"],
                    f"📢 EVOS:\n\n{text}"
                )
                success += 1
            except Exception:
                failed += 1

        await message.reply_text(
            Texts.MESSAGES["adm_bcast_ok"].format(ok=success, fail=failed),
            reply_markup=get_admin_keyboard()
        )
        context.user_data["state"] = State.ADM_MENU
        return


# ══════════════════════════════════════════════════════════════
#  INLINE HANDLER
# ══════════════════════════════════════════════════════════════
async def inline_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline tugmalar handleri"""
    query = update.callback_query
    await query.answer()

    data = query.data
    chat_id = query.message.chat_id
    user = db.get_user(chat_id)
    lang_id = user["lang_id"] if user else 1
    lang_key = get_lang_key(lang_id)
    buttons = Texts.BUTTONS[lang_key]

    # ─── Admin: buyurtma holati ───────────────────────────────
    if data.startswith("ostatus_"):
        if not is_admin(chat_id):
            return

        _, order_id, status = data.split("_", 2)
        order_id = int(order_id)
        db.update_order_status(order_id, status)

        order = db.get_order(order_id)
        if order:
            user_order = db.get_user(order["user_id"])
            if user_order:
                user_lang = user_order.get("lang_id", 1)
                status_text = ORDER_STATUS.get(status, {}).get(user_lang, status)
                try:
                    await context.bot.send_message(
                        order["user_id"],
                        f"📦 #{order_id}-buyurtmangiz:\n{status_text}"
                    )
                except Exception:
                    pass

        status_text_uz = ORDER_STATUS.get(status, {}).get(1, status)
        await query.edit_text(
            query.message.text + f"\n\n✅ Yangi holat: {status_text_uz}",
            reply_markup=None
        )
        return

    # ─── Admin: tahrirlash maydoni tanlash ───────────────────
    if data.startswith("editfield_"):
        if not is_admin(chat_id):
            return

        _, product_id, field = data.split("_", 2)
        context.user_data["edit_product_id"] = int(product_id)
        context.user_data["edit_field"] = field
        context.user_data["state"] = State.ADM_EDIT_VAL

        label = EDIT_FIELDS.get(field, field)
        await query.edit_text(f"{Texts.MESSAGES['adm_edit_val']} ({label})")
        return

    # ─── Sozlamalar ───────────────────────────────────────────
    if data.startswith("set_lang_"):
        new_lang = int(data.split("_")[-1])
        db.update_user(chat_id, "lang_id", new_lang)
        await query.edit_text(Texts.MESSAGES["lang_changed"][new_lang])
        await context.bot.send_message(
            chat_id,
            Texts.MESSAGES["main_menu"][new_lang],
            reply_markup=get_main_keyboard(new_lang)
        )
        return

    if data == "set_menu":
        await query.delete_message()
        await context.bot.send_message(
            chat_id,
            Texts.MESSAGES["main_menu"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        return

    # ─── Kategoriyalar ────────────────────────────────────────
    if data == "cat_root":
        categories = db.get_categories()
        await query.edit_message_text(
            Texts.MESSAGES["choose_category"][lang_id],
            reply_markup=get_category_keyboard(categories, lang_id)
        )
        return

    if data.startswith("cat_"):
        cat_id = int(data[4:])
        sub_categories = db.get_categories(cat_id)
        parent_category = db.get_category(cat_id)

        back_callback = f"cat_{parent_category['parent_id']}" if parent_category and parent_category[
            "parent_id"] else "cat_root"

        if sub_categories:
            await query.edit_message_text(
                Texts.MESSAGES["choose_category"][lang_id],
                reply_markup=get_category_keyboard(sub_categories, lang_id, back_callback)
            )
        else:
            products = db.get_products(cat_id)
            if products:
                await query.edit_message_text(
                    Texts.MESSAGES["choose_category"][lang_id],
                    reply_markup=get_product_keyboard(products, lang_id, back_callback)
                )
            else:
                await query.edit_message_text(
                    Texts.MESSAGES["no_products"][lang_id],
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton(buttons["back"], callback_data=back_callback)]
                    ])
                )
        return

    # ─── Mahsulot ─────────────────────────────────────────────
    if data.startswith("prod_back_"):
        product_id = int(data[10:])
        product = db.get_product(product_id)

        if product:
            products = db.get_products(product["category_id"])
            category = db.get_category(product["category_id"])
            back_callback = f"cat_{category['parent_id']}" if category and category["parent_id"] else "cat_root"

            try:
                await query.edit_message_text(
                    Texts.MESSAGES["choose_category"][lang_id],
                    reply_markup=get_product_keyboard(products, lang_id, back_callback)
                )
            except Exception:
                await query.delete_message()
                await context.bot.send_message(
                    chat_id,
                    Texts.MESSAGES["choose_category"][lang_id],
                    reply_markup=get_product_keyboard(products, lang_id, back_callback)
                )
        return

    if data.startswith("prod_"):
        product_id = int(data[5:])
        product = db.get_product(product_id)
        if not product:
            return

        avg_rating = db.get_average_rating(product_id)
        rating_text = f"\n⭐️ Reyting: {avg_rating}/5" if avg_rating else ""

        caption = (
            f"🍔 *{product[f'name_{lang_key}']}*{rating_text}\n"
            f"{Texts.MESSAGES['price'][lang_id]}{product['price']:,.0f} so'm"
            f"{Texts.MESSAGES['description'][lang_id]}{product[f'description_{lang_key}'] or '-'}\n\n"
            f"{Texts.MESSAGES['choose_quantity'][lang_id]}"
        )

        context.user_data["current_product"] = product_id

        if product["image"]:
            try:
                await query.delete_message()
                await context.bot.send_photo(
                    chat_id,
                    photo=product["image"],
                    caption=caption,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=get_quantity_keyboard(product_id, lang_id)
                )
                return
            except Exception:
                pass

        try:
            await query.edit_message_text(
                caption,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_quantity_keyboard(product_id, lang_id)
            )
        except Exception:
            await query.delete_message()
            await context.bot.send_message(
                chat_id,
                caption,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_quantity_keyboard(product_id, lang_id)
            )
        return

    # ─── Miqdor ───────────────────────────────────────────────
    if data.startswith("qty_"):
        _, product_id, quantity = data.split("_")
        product = db.get_product(int(product_id))

        if product:
            add_to_cart(context, product, int(quantity))
            await query.answer(Texts.MESSAGES["added_to_cart"][lang_id], show_alert=True)

            cart_text = get_cart_text(context, lang_id)
            try:
                await query.edit_message_text(cart_text, reply_markup=get_cart_keyboard(lang_id))
            except Exception:
                await query.delete_message()
                await context.bot.send_message(
                    chat_id,
                    cart_text,
                    reply_markup=get_cart_keyboard(lang_id)
                )
        return

    # ─── Savatcha ─────────────────────────────────────────────
    if data == "cart_show":
        cart_text = get_cart_text(context, lang_id)
        try:
            await query.edit_message_text(cart_text, reply_markup=get_cart_keyboard(lang_id))
        except Exception:
            pass
        return

    if data == "cart_confirm":
        if not context.user_data.get("cart"):
            await query.answer(Texts.MESSAGES["order_empty"][lang_id], show_alert=True)
            return

        await query.edit_message_text(
            Texts.MESSAGES["choose_order_type"][lang_id],
            reply_markup=get_order_type_keyboard(lang_id)
        )
        return

    if data.startswith("otype_"):
        order_type = data[6:]
        context.user_data["order_type"] = order_type

        if order_type == "delivery":
            await query.delete_message()
            await context.bot.send_message(
                chat_id,
                Texts.MESSAGES["ask_address"][lang_id],
                reply_markup=ReplyKeyboardRemove()
            )
            context.user_data["state"] = State.ADDRESS
        else:
            await query.delete_message()
            last_product = await save_order(
                context, chat_id, user, lang_id, "takeaway"
            )
            await context.bot.send_message(
                chat_id,
                Texts.MESSAGES["order_success"][lang_id],
                reply_markup=get_main_keyboard(lang_id)
            )
            context.user_data["state"] = State.MENU

            if last_product:
                await context.bot.send_message(
                    chat_id,
                    Texts.MESSAGES["ask_rating"][lang_id],
                    reply_markup=get_rating_keyboard(last_product)
                )
        return

    if data == "cart_clear":
        clear_cart(context)
        await query.edit_message_text(Texts.MESSAGES["cart_empty"][lang_id])
        await context.bot.send_message(
            chat_id,
            Texts.MESSAGES["main_menu"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        return

    if data == "cart_menu":
        await query.delete_message()
        await context.bot.send_message(
            chat_id,
            Texts.MESSAGES["main_menu"][lang_id],
            reply_markup=get_main_keyboard(lang_id)
        )
        return

    # ─── Reyting ──────────────────────────────────────────────
    if data.startswith("rate_"):
        _, product_id, score = data.split("_")
        db.add_rating(chat_id, int(product_id), int(score))
        stars = "⭐" * int(score)
        await query.edit_message_text(f"{Texts.MESSAGES['rating_success'][lang_id]} {stars}")
        return


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════
def main():
    """Botni ishga tushirish"""
    logger.info("🚀 EVOS Bot ishga tushirilmoqda...")

    application = Application.builder().token(TOKEN).build()

    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    application.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    application.add_handler(CallbackQueryHandler(inline_handler))

    logger.info("✅ Bot ishga tushdi!")
    application.run_polling()


if __name__ == "__main__":
    main()
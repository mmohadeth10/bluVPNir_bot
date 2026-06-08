
import re
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram import types
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
import query
from dotenv import load_dotenv
import os
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
import pytz
from functools import wraps
import aiohttp
from aiogram.fsm.state import State, StatesGroup
import flask 
from flask import request
import requests
import uuid
from aiogram.types import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


class CustomVolumeState(StatesGroup):
    waiting_for_volume = State()
# ===========================================================================================================================
# ===========================================================================================================================
import re  # این رو به بالای فایل اضافه کن (کنار بقیه importها)
import aiohttp
import psycopg2
from dotenv import load_dotenv
import os
from query import *
from query import init_database

init_database()
# اگر نیاز به استفاده از get_user_info دارید، از اسم کامل استفاده کنید:
# query.get_user_info_by_username("username")






# ======================================================================================

# ======================================================================================





# ========== تنظیمات پنل ==========
PANEL_URL = os.getenv("PANEL_URL")
PANEL_USERNAME = os.getenv("PANEL_USERNAME")
PANEL_PASSWORD = os.getenv("PANEL_PASSWORD")
load_dotenv()  # این مهمه
PANEL_TOKEN = os.getenv("PANEL_TOKEN")  # توکن رو از env میخونه

# دیکشنری برای ذخیره شمارنده آخرین اشتراک هر کاربر (در مموری)
last_counter = {}



# ===========================================================================================================================
# ===========================================================================================================================


TEHRAN_TZ = pytz.timezone('Asia/Tehran')


load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN, threaded=False)
dp = Dispatcher()

app = flask.Flask(__name__)
CHANNEL_JON = os.getenv("ID_CHANNEL_JOIN")
CHANNEL_PAY = os.getenv("ID_CHANNEL_PAY")
CHANNEL_SERVICES = os.getenv("ID_CHANNEL_SERVICES")

def is_manager(user_id):
    """بررسی می‌کند که آیا کاربر مدیرکل است یا خیر"""
    manager_id_str = os.getenv("manager")
    if manager_id_str and manager_id_str.isdigit():
        return user_id == int(manager_id_str)
    return False

def is_admin(user_id):
    return user_id in query.get_admin()

# در ابتدای فایل، جایی که سایر دیکشنری‌ها تعریف شده‌اند، اضافه کنید:

user_state = {}
waiting_for_admin = {}
waiting_for_delete_admin = {}
waiting_for_sub = {}
waiting_for_delete_sub = {}
waiting_for_amount = {} 
user_payments = {}
payment_messages = {}
waiting_for_vip = {}
waiting_for_delete_vip = {}
waiting_for_price = {}
waiting_for_purchase = {}
waiting_for_rename = {} 
user_subs_state = {}     
waiting_for_partner = {}
waiting_for_delete_partner = {}
waiting_for_partner_request = {}  
partner_answers = {} 
waiting_for_user_management = {}  
waiting_for_wallet_amount = {}    
wallet_action = {}                 
waiting_for_setting = {}  
waiting_for_test_sub = {}

# سوالات پنل همکاری
PARTNER_QUESTIONS = [
    "{p_emoji001} فروش شما به چه صورت است؟",
    "{p_emoji002} در هفته چقدر فروش دارید؟",
    "{p_emoji003} مغازه دار هستید یا به صورت مجازی فروش دارید؟"
]


# همچنین size_names باید تعریف شود (در تابع my_subscriptions)
size_names = {
    '1gig': '1 گیگ',
    '2gig': '2 گیگ',
    '3gig': '3 گیگ',
    '4gig': '4 گیگ',
    '5gig': '5 گیگ',
    '10gig': '10 گیگ'
}

###
EMOJIS = {
    "{p_emoji000}": '<tg-emoji emoji-id="5140999334174655345">0️⃣</tg-emoji>',
    "{p_emoji001}": '<tg-emoji emoji-id="5141109049114232089">1️⃣</tg-emoji>',
    "{p_emoji002}": '<tg-emoji emoji-id="5140871649091912628">2️⃣</tg-emoji>',
    "{p_emoji003}": '<tg-emoji emoji-id="5141399818400170896">3️⃣</tg-emoji>',
    "{p_emoji004}": '<tg-emoji emoji-id="5138822752123225428">4️⃣</tg-emoji>',
    "{p_emoji005}": '<tg-emoji emoji-id="5141062672057369534">5️⃣</tg-emoji>',
    "{p_emoji006}": '<tg-emoji emoji-id="5139005588881015916">6️⃣</tg-emoji>',
    "{p_emoji007}": '<tg-emoji emoji-id="5140999557512954818">7️⃣</tg-emoji>',
    "{p_emoji008}": '<tg-emoji emoji-id="5141013683660391172">8️⃣</tg-emoji>',
    "{p_emoji009}": '<tg-emoji emoji-id="5141137309999039199">9️⃣</tg-emoji>',
    "{p_emoji0}": '<tg-emoji emoji-id="5774124178424733773">🔑</tg-emoji>',
    "{p_emoji00}": '<tg-emoji emoji-id="5773870637915315732">🔑</tg-emoji>',
    "{p_emoji1}": '<tg-emoji emoji-id="5314504236132747481">⁉️</tg-emoji>',
    "{p_emoji2}": '<tg-emoji emoji-id="5472055112702629499">👋</tg-emoji>',
    "{p_emoji3}": '<tg-emoji emoji-id="5427168083074628963">💎</tg-emoji>',
    "{p_emoji4}": '<tg-emoji emoji-id="5803197211483314102">🖤</tg-emoji>',
    "{p_emoji5}": '<tg-emoji emoji-id="5346112927688574301">◀️</tg-emoji>',
    "{p_emoji6}": '<tg-emoji emoji-id="5443038326535759644">💬</tg-emoji>',
    "{p_emoji7}": '<tg-emoji emoji-id="5348332751470739727">📃</tg-emoji>',
    "{p_emoji8}": '<tg-emoji emoji-id="5348064629547351986">🏡</tg-emoji>',
    "{p_emoji9}": '<tg-emoji emoji-id="5348323259593014362">💬</tg-emoji>',
    "{p_emoji10}": '<tg-emoji emoji-id="5774124178424733773">🔑</tg-emoji>',
    "{p_emoji11}": '<tg-emoji emoji-id="5348362704572664028">🚫</tg-emoji>',
    "{p_emoji12}": '<tg-emoji emoji-id="5348292765325212780">⚙️</tg-emoji>',
    "{p_emoji13}": '<tg-emoji emoji-id="5348191451341668809">✅</tg-emoji>',
    "{p_emoji14}": '<tg-emoji emoji-id="5348392971207194994">💰</tg-emoji>',
    "{p_emoji15}": '<tg-emoji emoji-id="5348027727188344540">📲</tg-emoji>',
    "{p_emoji16}": '<tg-emoji emoji-id="5345976085735558094">🛒</tg-emoji>',
    "{p_emoji17}": '<tg-emoji emoji-id="5346136537123801643">👤</tg-emoji>',
    "{p_emoji18}": '<tg-emoji emoji-id="5346227465876423936">💳</tg-emoji>',
    "{p_emoji19}": '<tg-emoji emoji-id="5345835159268641541">📋</tg-emoji>',
    "{p_emoji20}": '<tg-emoji emoji-id="5346267671065281783">💸</tg-emoji>',
    "{p_emoji21}": '<tg-emoji emoji-id="6026147640968744910">✅</tg-emoji>',
    "{p_emoji22}": '<tg-emoji emoji-id="5911101139444567404">💸</tg-emoji>',
    "{p_emoji23}": '<tg-emoji emoji-id="5348183728990468765">👁‍🗨</tg-emoji>',
    "{p_emoji24}": '<tg-emoji emoji-id="5904411483067913231">🆔</tg-emoji>',
    "{p_emoji25}": '<tg-emoji emoji-id="5443038326535759644">💬</tg-emoji>',
    "{p_emoji26}": '<tg-emoji emoji-id="5803392202998551545">🕛</tg-emoji>',
    "{p_emoji27}": '<tg-emoji emoji-id="5210956306952758910">👀</tg-emoji>',
    "{p_emoji28}": '<tg-emoji emoji-id="5983262173474853675">🔗</tg-emoji>',
    "{p_emoji29}": '<tg-emoji emoji-id="5447410659077661506">🌐</tg-emoji>',
    "{p_emoji30}": '<tg-emoji emoji-id="5983481311296230082">🤖</tg-emoji>',
    "{p_emoji31}": '<tg-emoji emoji-id="5456140674028019486">⚡️</tg-emoji>',
    "{p_emoji32}": '<tg-emoji emoji-id="4972530534774211662">🎬</tg-emoji>',
    "{p_emoji33}": '<tg-emoji emoji-id="4913642392797578791">✅</tg-emoji>',
    "{p_emoji34}": '<tg-emoji emoji-id="5794339060478645766">📶</tg-emoji>',
    "{p_emoji35}": '<tg-emoji emoji-id="5776217111693106315">❌</tg-emoji>',
    "{p_emoji36}": '<tg-emoji emoji-id="5794362687093740845">📶</tg-emoji>',
    "{p_emoji37}": '<tg-emoji emoji-id="5415655814079723871">🔝</tg-emoji>',
    "{p_emoji38}": '<tg-emoji emoji-id="5803143039060808890">🤖</tg-emoji>',
    "{p_emoji39}": '<tg-emoji emoji-id="5325547803936572038">✨</tg-emoji>',
    "{p_emoji40}": '<tg-emoji emoji-id="5830372405867975866">👍</tg-emoji>',
    "{p_emoji41}": '<tg-emoji emoji-id="5931318237701606442">⏺️</tg-emoji>',
    "{p_emoji42}": '<tg-emoji emoji-id="5908958028073275934">💰</tg-emoji>',
    "{p_emoji43}": '<tg-emoji emoji-id="5780560530515171033">🛍</tg-emoji>',
    "{p_emoji44}": '<tg-emoji emoji-id="5282843764451195532">🖥</tg-emoji>',
    "{p_emoji45}": '<tg-emoji emoji-id="5908990051349434897">🤝</tg-emoji>',
    "{p_emoji46}": '<tg-emoji emoji-id="5895371328529108784">💻</tg-emoji>',
    "{p_emoji47}": '<tg-emoji emoji-id="5834744450647069923">📆</tg-emoji>',
    "{p_emoji48}": '<tg-emoji emoji-id="5397916757333654639">➕</tg-emoji>',
    "{p_emoji49}": '<tg-emoji emoji-id="5447644880824181073">⚠️</tg-emoji>',
    "{p_emoji50}": '<tg-emoji emoji-id="5346192285799302524">📃</tg-emoji>',
    "{p_emoji51}": '<tg-emoji emoji-id="5206607081334906820">✔️</tg-emoji>',
    "{p_emoji52}": '<tg-emoji emoji-id="5296369303661067030">🔒</tg-emoji>',
    "{p_emoji53}": '<tg-emoji emoji-id="5210952531676504517">❌</tg-emoji>',
    "{p_emoji54}": '<tg-emoji emoji-id="5908977754858066482">🛒</tg-emoji>',
    "{p_emoji55}": '<tg-emoji emoji-id="5296533616224906961">💬</tg-emoji>',
    "{p_emoji56}": '<tg-emoji emoji-id="5818774589714468177">💻</tg-emoji>',
    "{p_emoji57}": '<tg-emoji emoji-id="5296533616224906961">💬</tg-emoji>',
    "{p_emoji58}": '<tg-emoji emoji-id="5348224471050238603">✏️</tg-emoji>',
    "{p_emoji59}": '<tg-emoji emoji-id="5346024704765347251">🪪</tg-emoji>',
 #   "{p_emoji60}": '<tg-emoji emoji-id="5346192285799302524">📃</tg-emoji>',
}



# ====================================================
# ====================================================

def convert_to_jalali(date_str):
    """تبدیل تاریخ میلادی به شمسی"""
    if not date_str:
        return "نامشخص"
    try:
        if isinstance(date_str, str):
            date_str = date_str.split('.')[0]
            # استفاده از datetime معمولی
            from datetime import datetime
            dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        else:
            dt = date_str
        
        import jdatetime
        jalali_date = jdatetime.datetime.fromgregorian(datetime=dt)
        return jalali_date.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        print(f"خطا در تبدیل تاریخ: {e}")
        return str(date_str)

def convert_date_to_jalali(date_str):
    """تبدیل فقط تاریخ به شمسی"""
    if not date_str:
        return "نامشخص"
    try:
        if isinstance(date_str, str):
            date_str = date_str.split(' ')[0]
            from datetime import datetime
            dt = datetime.strptime(date_str, '%Y-%m-%d')
        else:
            dt = date_str
        
        import jdatetime
        jalali_date = jdatetime.datetime.fromgregorian(datetime=dt)
        return jalali_date.strftime('%Y-%m-%d')
    except Exception as e:
        print(f"خطا در تبدیل تاریخ: {e}")
        return str(date_str)
    



# ==================================================
#
#
#
# ============================================
def validate_sub_link(link: str) -> bool:
    """
    اعتبارسنجی لینک ساب
    باید با http:// یا https:// شروع شود و فرمت URL معتبری داشته باشد
    """
    link = link.strip()
    
    # بررسی شروع با http:// یا https://
    if not (link.startswith("http://") or link.startswith("https://")):
        return False
    
    # الگوی دقیق‌تر برای URL
    url_pattern = re.compile(
        r'^https?://'  # http:// یا https://
        r'([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+'  # دامنه
        r'[a-zA-Z]{2,}'  # پسوند
        r'(:\d+)?'  # پورت (اختیاری)
        r'(/.*)?$'  # مسیر (اختیاری)
    )
    
    return bool(url_pattern.match(link))

def validate_vless_config(config: str) -> bool:
    """
    اعتبارسنجی کانفیگ vless
    باید با vless:// شروع شود و حداقل ساختار اولیه را داشته باشد
    """
    if not config.startswith("vless://"):
        return False
    
    # بررسی وجود @ در کانفیگ (آدرس)
    if "@" not in config:
        return False
    
    return True

def p(text):
    for key, value in EMOJIS.items():
        text = text.replace(key, value)
    return text



# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
def calculate_remaining(total: str, used: str) -> str:
    """
    محاسبه حجم باقی مانده از دو رشته مثل '7.00GB' و '4.71GB'
    
    مثال:
    calculate_remaining('7.00 GB', '4.71 GB') -> '2.29 GB'
    calculate_remaining('10GB', '3.2GB') -> '6.8 GB'
    """
    if not total or not used:
        return "نامشخص"
    
    if total == "نامشخص" or used == "نامشخص":
        return "نامشخص"
    
    try:
        # استخراج عدد و واحد از total
        total_match = re.search(r'([\d\.]+)\s*(GB|MB|TB)', str(total), re.IGNORECASE)
        # استخراج عدد و واحد از used
        used_match = re.search(r'([\d\.]+)\s*(GB|MB|TB)', str(used), re.IGNORECASE)
        
        if not total_match or not used_match:
            return "نامشخص"
        
        total_num = float(total_match.group(1))
        used_num = float(used_match.group(1))
        unit = total_match.group(2).upper()
        
        remaining = total_num - used_num
        
        if remaining < 0:
            remaining = 0
        
        # فرمت کردن خروجی
        if unit == "TB":
            if remaining >= 1:
                return f"{remaining:.2f} TB"
            else:
                return f"{remaining * 1024:.2f} GB"
        elif unit == "GB":
            if remaining >= 1:
                return f"{remaining:.2f} GB"
            else:
                return f"{remaining * 1024:.2f} MB"
        else:  # MB
            if remaining >= 1024:
                return f"{remaining / 1024:.2f} GB"
            else:
                return f"{remaining:.2f} MB"
                
    except Exception as e:
        print(f"خطا در محاسبه باقی‌مانده: {e}")
        return "نامشخص"

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
#        [
#        KeyboardButton(text=" ",icon_custom_emoji_id="5771855752792642807",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="5771855752792642807",style="danger"),
#
#
#        KeyboardButton(text=" ",icon_custom_emoji_id="5774124178424733773",style="danger"),
#
#        KeyboardButton(text=" ",icon_custom_emoji_id="6016973376076124736",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="6017308469424558492",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="6016864537309876668",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="6016992003349286986",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="6017021900616634804",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="6017303534507135690",style="danger"),
#
#        KeyboardButton(text=" ",icon_custom_emoji_id="5773870637915315732",style="danger"),
#        
#
#        KeyboardButton(text=" ",icon_custom_emoji_id="5771855752792642807",style="danger"),
#        KeyboardButton(text=" ",icon_custom_emoji_id="5771855752792642807",style="danger")
#        ],
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
def get_main_keyboard(user_id):
    keyboard = [
        [KeyboardButton(text="خرید اشتراک",icon_custom_emoji_id="5377660214096974712",style="primary")],
        [KeyboardButton(text="اشتراک تست",icon_custom_emoji_id="5406756500108501710", style="success"),
         KeyboardButton(text="افزایش موجودی",icon_custom_emoji_id="5397916757333654639",style="success")],
        [KeyboardButton(text="اشتراک های من",icon_custom_emoji_id="5346192285799302524"),
         KeyboardButton(text="پروفایل",icon_custom_emoji_id="5346136537123801643")],
        [KeyboardButton(text="آموزش اتصال",icon_custom_emoji_id="5422439311196834318",style="success"),
        KeyboardButton(text="پشتیبانی",icon_custom_emoji_id="5202216593966244027", style="danger"),
        KeyboardButton(text="پنل همکاری",icon_custom_emoji_id="5908990051349434897",style="primary")],
    ]

    if is_admin(user_id):
        keyboard.append([
            KeyboardButton(text="مدیریت",icon_custom_emoji_id="5341715473882955310",style="primary")
        ])

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# دیکشنری برای ذخیره لینک‌های ثابت
channel_invite_links = {}

async def init_channel_invite_links():
    """در زمان استارت ربات اجرا شود"""
    channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
    
    for channel_id in channel_ids:
        channel_id = channel_id.strip()
        try:
            invite_link = await bot.create_chat_invite_link(
                chat_id=int(channel_id),
                member_limit=0,  # بدون محدودیت
                expire_date=None  # بدون انقضا
            )
            channel_invite_links[channel_id] = invite_link.invite_link
            print(f"✅ لینک کانال {channel_id} ساخته شد")
        except Exception as e:
            print(f"❌ خطا: {e}")

async def get_channel_invite_link_fixed(channel_id):
    """دریافت لینک ثابت کانال"""
    return channel_invite_links.get(str(channel_id))

async def get_join_keyboard(not_joined_channels):
    """ساخت دکمه‌های عضویت با لینک ثابت"""
    channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
    
    buttons = []
    for channel_id in channel_ids:
        channel_id = channel_id.strip()
        if channel_id in not_joined_channels:
            channel_name = await get_channel_name(channel_id)
            invite_link = await get_channel_invite_link_fixed(int(channel_id))
            
            if invite_link:
                buttons.append([InlineKeyboardButton(text=f"{channel_name}",icon_custom_emoji_id="5424818078833715060",style="primary", url=invite_link)])
            else:
                buttons.append([InlineKeyboardButton(text=f"خطا در دریافت لینک این کانال",icon_custom_emoji_id="5210952531676504517", url=invite_link, style="danger")])
    
    buttons.append([InlineKeyboardButton(text="تایید عضویت",icon_custom_emoji_id="5206607081334906820", callback_data="check_join", style="success")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
    return wrapper

def require_join(func):
    """دکوراتور برای بررسی عضویت کاربر قبل از اجرای هندلر (ادمین‌ها نیاز به عضویت ندارند)"""
    @wraps(func)
    async def wrapper(message: Message, *args, **kwargs):
        user_id = message.from_user.id
        
        # ✅ اگر کاربر ادمین است، بدون بررسی عضویت، هندلر را اجرا کن
        if is_admin(user_id):
            return await func(message, *args, **kwargs)
        
        # بررسی عضویت برای کاربران عادی
        not_joined_channels = await check_join(user_id)
        
        if not_joined_channels:
            # دریافت نام کانال‌هایی که کاربر عضو نیست
            channel_names = []
            channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
            
            for channel_id in channel_ids:
                channel_id = channel_id.strip()
                if channel_id in not_joined_channels:
                    name = await get_channel_name(channel_id)
                    channel_names.append(name)
            
            channel_count = len(not_joined_channels)
            channel_text = "کانال‌های زیر" if channel_count > 1 else "کانال زیر"
            
            text = (
                f"{{p_emoji52}} برای استفاده از ربات باید ابتدا در {channel_text} عضو شوید:\n\n"
            )
            
            for idx, name in enumerate(channel_names, 1):
                text += f"{idx}. {name}\n"
            
            text += f"\n پس از عضویت، روی دکمه «عضو شدم {{p_emoji51}}» کلیک کنید."
            
            kb, _ = await get_join_keyboard(not_joined_channels)
            
            await message.answer(p(text), reply_markup=kb, parse_mode="HTML")
            return
        
        # اگر عضو است، هندلر اصلی اجرا شود
        return await func(message, *args, **kwargs)
    
    return wrapper

def require_join_callback(func):
    """دکوراتور برای بررسی عضویت در کال‌بک‌ها (ادمین‌ها نیاز به عضویت ندارند)"""
    @wraps(func)
    async def wrapper(callback: CallbackQuery, *args, **kwargs):
        user_id = callback.from_user.id
        
        # ✅ اگر کاربر ادمین است، بدون بررسی عضویت، هندلر را اجرا کن
        if is_admin(user_id):
            return await func(callback, *args, **kwargs)
        
        # بررسی عضویت برای کاربران عادی
        not_joined_channels = await check_join(user_id)
        
        if not_joined_channels:
            # دریافت نام کانال‌هایی که کاربر عضو نیست
            channel_names = []
            channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
            
            for channel_id in channel_ids:
                channel_id = channel_id.strip()
                if channel_id in not_joined_channels:
                    name = await get_channel_name(channel_id)
                    channel_names.append(name)
            
            channel_count = len(not_joined_channels)
            channel_text = "کانال‌های زیر" if channel_count > 1 else "کانال زیر"
            
            text = (f"{{p_emoji52}} برای استفاده از ربات باید ابتدا در {channel_text} عضو شوید:\n\n")
            
            for idx, name in enumerate(channel_names, 1):
                text += f"{idx}. {name}\n"
            
            text += f"\n<b> پس از عضویت، روی دکمه «تایید عضویت {{p_emoji51}}» کلیک کنید.</b>"
            
            kb, _ = await get_join_keyboard(not_joined_channels)
            
            await callback.message.answer(p(text), reply_markup=kb, parse_mode="HTML")
            await callback.answer()
            return
        
        # اگر عضو است، هندلر اصلی اجرا شود
        return await func(callback, *args, **kwargs)
    
    return wrapper

async def check_join(user_id):
    """بررسی عضویت کاربر در همه کانال‌ها (ادمین‌ها نیازی به بررسی ندارند)"""
    # ✅ اگر کاربر ادمین است، مستقیماً برگردان
    if is_admin(user_id):
        return []
    
    channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
    not_joined_channels = []
    
    for channel_id in channel_ids:
        channel_id = channel_id.strip()
        try:
            member = await bot.get_chat_member(int(channel_id), user_id)
            if member.status not in ["member", "creator", "administrator"]:
                not_joined_channels.append(channel_id)
        except Exception as e:
            print(f"❌ خطا در بررسی کانال {channel_id}: {e}")
            not_joined_channels.append(channel_id)
    
    return not_joined_channels

async def get_channel_name(channel_id):
    """دریافت نام کانال از تلگرام"""
    try:
        chat = await bot.get_chat(int(channel_id))
        if chat.title:
            return chat.title
        else:
            return f"کانال {channel_id}"
    except Exception as e:
        print(f"❌ خطا در دریافت نام کانال {channel_id}: {e}")
        return f"کانال ناشناس"
    
# دیکشنری برای کش کردن نام کانال‌ها
channel_names_cache = {}

async def get_channel_name_cached(channel_id):
    """دریافت نام کانال با کش کردن برای کاهش درخواست به API تلگرام"""
    if channel_id in channel_names_cache:
        return channel_names_cache[channel_id]
    
    try:
        chat = await bot.get_chat(int(channel_id))
        name = chat.title if chat.title else f"کانال {channel_id}"
        channel_names_cache[channel_id] = name
        return name
    except Exception as e:
        print(f"❌ خطا در دریافت نام کانال {channel_id}: {e}")
        return f"کانال ناشناس"
    

# ===========================================================================================================================
# ===========================================================================================================================
async def send_new_user_notification(user_id: int, username: str, first_name: str):
    """ارسال نوتیفیکیشن کاربر جدید به کانال سرویس‌ها"""
    CHANNEL_SERVICES = os.getenv("ID_CHANNEL_SERVICES")
    if not CHANNEL_SERVICES:
        print("⚠️ ID_CHANNEL_SERVICES در env تنظیم نشده است!")
        return
    
    try:
        # دکمه‌های اینلاین
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="⭐ تبدیل به VIP", callback_data=f"make_vip_{user_id}", style="success"),
                    InlineKeyboardButton(text="❌ رد", callback_data=f"reject_user_{user_id}", style="danger")
                ]
            ]
        )
        
        # متن پیام
        text = (
            f"👤 <b>کاربر جدید به ربات پیوست!</b>\n\n"
            f"🆔 <b>آیدی عددی:</b> <code>{user_id}</code>\n"
            f"📝 <b>نام کاربری:</b> {f'@{username}' if username else 'ندارد'}\n"
            f"👤 <b>نام:</b> {first_name}\n"
            f"📅 <b>تاریخ عضویت:</b> {query.get_tehran_jalali()}\n\n"
            f"✅ <b>برای تبدیل این کاربر به VIP، روی دکمه زیر کلیک کنید.</b>"
        )
        
        await bot.send_message(
            chat_id=CHANNEL_SERVICES,
            text=text,
            reply_markup=kb,
            parse_mode="HTML"
        )

    except Exception as e:
        print(f"❌ خطا در ارسال نوتیفیکیشن: {e}")



# ===========================================================================================================================
@dp.message(Command("check_panel_data"))
async def check_panel_data(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    panel_username = "KhodM"  # یا هر نام کاربری دیگه
    
    user_info = await query.get_user_info_by_username(panel_username)

    if not user_info:
        print("❌ user_info is None")
        return None
    
    if user_info:
        text = "📊 **اطلاعات خام از پنل:**\n\n"
        text += f"data_limit: {user_info.get('data_limit')}\n"
        text += f"used_traffic: {user_info.get('used_traffic')}\n"
        text += f"expire: {user_info.get('expire')}\n"
        text += f"status: {user_info.get('status')}\n"
        await message.answer(text, parse_mode="Markdown")
    else:
        await message.answer("❌ اطلاعاتی دریافت نشد!")

@dp.message(Command("debug_panel"))
async def debug_panel(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    import sqlite3
    conn = sqlite3.connect(query.data_users)
    cursor = conn.cursor()
    cursor.execute("SELECT panel_username FROM user_subscriptions WHERE panel_username IS NOT NULL AND panel_username != '' LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        await message.answer("❌ هیچ panel_username ای در دیتابیس پیدا نشد!")
        return
    
    panel_username = row[0]
    
    info = await query.get_user_subscription_info(panel_username)
    
    if info:
        # ✅ استفاده از HTML به جای Markdown برای جلوگیری از خطای parse
        text = f"<b>📊 اطلاعات دریافتی از پنل برای {panel_username}:</b>\n\n"
        text += f"subscription_id: <code>{info.get('subscription_id')}</code>\n"
        text += f"status: <code>{info.get('status')}</code>\n"
        text += f"status_text: <code>{info.get('status_text')}</code>\n"
        text += f"total_data: <code>{info.get('total_data')}</code>\n"
        text += f"used_data: <code>{info.get('used_data')}</code>\n"
        text += f"remaining_data: <code>{info.get('remaining_data')}</code>\n"
        text += f"expiry_date: <code>{info.get('expiry_date')}</code>\n"
        text += f"config_links count: <code>{len(info.get('config_links', []))}</code>\n"
        await message.answer(text, parse_mode="HTML")  # ✅ استفاده از HTML
    else:
        await message.answer(f"❌ اطلاعاتی برای {panel_username} دریافت نشد!")

# ===========================================================================================================================
# ===========================================================================================================================
@dp.message(Command("refresh_token"))
async def cmd_refresh_token(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ شما دسترسی ندارید!")
    
    await message.answer("🔄 در حال دریافت توکن جدید از پنل...")
    
    token = await query.refresh_panel_token()
    
    if token:
        await message.answer(f"✅ توکن جدید دریافت و ذخیره شد!\n\n`{token[:50]}...`", parse_mode="Markdown")
    else:
        await message.answer("❌ خطا در دریافت توکن! لطفاً اطلاعات پنل را بررسی کنید.")


@dp.message(Command("check_token"))
async def cmd_check_token(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ شما دسترسی ندارید!")
    
    token = query.get_panel_token()
    
    if token:
        await message.answer(f"✅ توکن در دیتابیس وجود دارد:\n\n`{token[:50]}...`", parse_mode="Markdown")
    else:
        await message.answer("❌ توکنی در دیتابیس وجود ندارد!")

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
@dp.message(Command("start"))
async def start_handler(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # بررسی عضویت در همه کانال‌ها
    not_joined_channels = await check_join(user_id)
    
    if not_joined_channels:
        # دریافت نام کانال‌هایی که کاربر عضو نیست
        channel_names = []
        channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
        
        for channel_id in channel_ids:
            channel_id = channel_id.strip()
            if channel_id in not_joined_channels:
                name = await get_channel_name(channel_id)
                channel_names.append(name)
        
        channel_count = len(not_joined_channels)
        channel_text = "کانال‌های زیر" if channel_count > 1 else "کانال زیر"
        
        text = (
            f"{{p_emoji52}} برای استفاده از ربات باید در کانال های زیر عضو شوید:\n\n"
        )
        
        for idx, name in enumerate(channel_names, 1):
            text += f"{idx}. {name}\n"
        
        text += f"\n<b> پس از عضویت، روی دکمه «تایید عضویت {{p_emoji51}}» کلیک کنید.</b>"
        
        ikb = await get_join_keyboard(not_joined_channels)


        kb = get_main_keyboard(user_id)
        await message.answer(
            p("{p_emoji6}سلام {}، به {p_emoji00}bluVPN Bot خوش آمدید.{p_emoji4}").format(
            message.from_user.first_name),
        reply_markup=kb,
        parse_mode="HTML"
    )
        await message.answer(p(text), reply_markup=ikb, parse_mode="HTML")
        return
    
    is_new_user = not query.user_exists(user_id)
    
    # اگر کاربر در همه کانال‌ها عضو است
    query.insert_user(user_id, username)

    if is_new_user:
        await send_new_user_notification(user_id, username, first_name)
    
    kb = get_main_keyboard(user_id)
    
    await message.answer(
        p("{p_emoji6}سلام {}، به {p_emoji00}bluVPN Bot خوش آمدید.{p_emoji4}\n"
          "{p_emoji7}برای ادامه یکی از گزینه‌های زیر را انتخاب کنید.").format(first_name),
        reply_markup=kb,
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "check_join")
async def check_join_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # بررسی مجدد عضویت
    not_joined_channels = await check_join(user_id)
    
    if not_joined_channels:
        # دریافت نام کانال‌هایی که کاربر عضو نیست
        channel_names = []
        channel_ids = CHANNEL_JON.split(',') if ',' in CHANNEL_JON else [CHANNEL_JON]
        
        for channel_id in channel_ids:
            channel_id = channel_id.strip()
            if channel_id in not_joined_channels:
                name = await get_channel_name(channel_id)
                channel_names.append(name)
        
        channel_count = len(not_joined_channels)
        channel_text = "کانال‌های زیر" if channel_count > 1 else "کانال زیر"
        
        text = (
            f"{{p_emoji52}} شما هنوز در کانال های زیر عضو نشده‌اید: {{p_emoji53}}\n\n"
        )
        
        for idx, name in enumerate(channel_names, 1):
            text += f"{idx}. {name}\n"
        
        text += f"\n<b> پس از عضویت، روی دکمه «تایید عضویت {{p_emoji51}}» کلیک کنید.</b>"
        
        kb= await get_join_keyboard(not_joined_channels)
        
        await callback.message.edit_text(p(text), reply_markup=kb, parse_mode="HTML")
        await callback.answer("❌ شما هنوز در همه کانال‌ها عضو نشده‌اید!", show_alert=False)
        return
    
    # عضویت تایید شد
    query.insert_user(user_id, callback.from_user.username)
    
    await callback.message.delete()
    
    kb = get_main_keyboard(user_id)
    
    await callback.message.answer(
        p("{p_emoji6}سلام {}، به {p_emoji00}bluVPN Bot خوش آمدید.{p_emoji4}\n"
          "{p_emoji7}برای ادامه یکی از گزینه‌های زیر را انتخاب کنید.").format(
            callback.from_user.first_name,
        ),
        reply_markup=kb,
        parse_mode="HTML"
    )
    
    await callback.answer("عضویت شما تایید شد! ✅", show_alert=False)


@dp.callback_query(F.data.startswith("make_vip_"))
async def make_user_vip(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[2])
    
    # بررسی وجود کاربر در دیتابیس
    if not query.user_exists(user_id):
        await callback.answer("❌ کاربر مورد نظر یافت نشد!", show_alert=True)
        
        # ویرایش پیام در کانال
        await callback.message.edit_text(
            f"{callback.message.text}\n\n❌ **خطا:** کاربر مورد نظر یافت نشد!",
            parse_mode="HTML"
        )
        return
    
    # تبدیل به VIP
    query.set_vip(user_id, True)
    
    # اطلاع به کاربر
    try:
        await bot.send_message(
            user_id,
            f"⭐ <b>تبریک! شما به جمع کاربران VIP پیوستید!</b>\n\n"
            f"✅ از این پس می‌توانید از روش پرداخت کارت به کارت استفاده کنید.\n"
            f"🎁 امکانات ویژه در انتظار شماست.",
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"❌ خطا در ارسال پیام به کاربر: {e}")

    kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="درخواست تایید شد", callback_data="null", style="success")],
            ]
        )
    
    # ویرایش پیام در کانال
    await callback.message.edit_text(
        f"{callback.message.text}\n\n✅ <b>وضعیت: کاربر VIP شد</b>\n✅ تبدیل شده توسط: {callback.from_user.full_name}",
        reply_markup=kb,
        parse_mode="HTML"
    )
    
    await callback.answer("✅ کاربر با موفقیت VIP شد!", show_alert=True)


@dp.callback_query(F.data.startswith("reject_user_"))
async def reject_user(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[2])

    kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="درخواست رد شد", callback_data="null", style="danger")],
            ]
        )
    
    # ویرایش پیام در کانال
    await callback.message.edit_text(
        f"{callback.message.text}\n\n❌ رد شده توسط: {callback.from_user.full_name}",
        reply_markup=kb,
        parse_mode="HTML"
    )
    
    await callback.answer("❌ کاربر رد شد!", show_alert=True)
    

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
##### message Handle Buy Service
@dp.message(F.text == "خرید اشتراک")
@require_join
async def buy_service(message: Message):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="tuunel سرور تانل",icon_custom_emoji_id="5346024644635804737", callback_data="panel1", style="primary")],
            #[InlineKeyboardButton(text=" 420,000T | استارلینک ",icon_custom_emoji_id="5346024644635804737", callback_data="panel2")]
            ])

    await message.answer(
        p(
        "<b>{p_emoji16} [VPNفروشگاه بلو] مزایای خرید از{p_emoji3}</b>\n\n"
        "<b>{p_emoji39}تحویل انی از ربات{p_emoji38}</b>\n"
        "<b>{p_emoji37}پرسرعت و بدون محدودیت کاربر!{p_emoji36}</b>\n"
        "<b>{p_emoji35}بدون فیلتر، قطعی و کندی {p_emoji34}  </b>\n"
        "<b>{p_emoji33} مناسب بازی | {p_emoji32} استریم | {p_emoji31}دانلود سریع </b>\n"
        "<b>{p_emoji30} چت جی بی تی و... هم کامل اوکیه با سرورامون{p_emoji29}</b>\n"
        "<b>{p_emoji28} دارای لینک ساب جهت دیدن حجم {p_emoji27}</b>\n"
        "<b>{p_emoji26}و تا آخرین مگابایت پشتیبانیش با خودمه {p_emoji25}</b>\n"
        "<b>                                       یعنی @TS_MMD10 {p_emoji0}</b>\n\n\n"
        "لطفا نوع پنل مورد نظر خود را برای ساخت کانفیگ انتخاب کنید:"
        ),
        parse_mode="HTML",
        reply_markup=kb
        )

@dp.callback_query(F.data == "bay_sub")
async def back_handler(callback: CallbackQuery):
    # ساخت کیبورد خرید
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="tuunel سرور تانل",icon_custom_emoji_id="5346024644635804737", callback_data="panel1", style="primary")],
            #[InlineKeyboardButton(text=" 420,000T | استارلینک ",icon_custom_emoji_id="5346024644635804737", callback_data="panel2")]
            ])
        

    
    # ویرایش پیام فعلی
    try:
        await callback.message.edit_text(
            p(
        "<b>{p_emoji16} [VPNفروشگاه بلو] مزایای خرید از{p_emoji3}</b>\n\n"
        "<b>{p_emoji39}تحویل انی از ربات{p_emoji38}</b>\n"
        "<b>{p_emoji37}پرسرعت و بدون محدودیت کاربر!{p_emoji36}</b>\n"
        "<b>{p_emoji35}بدون فیلتر، قطعی و کندی {p_emoji34}  </b>\n"
        "<b>{p_emoji33} مناسب بازی | {p_emoji32} استریم | {p_emoji31}دانلود سریع </b>\n"
        "<b>{p_emoji30} چت جی بی تی و... هم کامل اوکیه با سرورامون{p_emoji29}</b>\n"
        "<b>{p_emoji28} دارای لینک ساب جهت دیدن حجم {p_emoji27}</b>\n"
        "<b>{p_emoji26}و تا آخرین مگابایت پشتیبانیش با خودمه {p_emoji25}</b>\n"
        "<b>                                       یعنی @TS_MMD10 {p_emoji0}</b>\n\n\n"
        "لطفا نوع پنل مورد نظر خود را برای ساخت کانفیگ انتخاب کنید:"
        ),
        parse_mode="HTML",
        reply_markup=kb
        )
    except Exception as e:
        # اگر پیام قابل ویرایش نبود، پیام جدید بفرست
        await callback.message.answer(
            p(
        "<b>{p_emoji16} [VPNفروشگاه بلو] مزایای خرید از{p_emoji3}</b>\n\n"
        "<b>{p_emoji39}تحویل انی از ربات{p_emoji38}</b>\n"
        "<b>{p_emoji37}پرسرعت و بدون محدودیت کاربر!{p_emoji36}</b>\n"
        "<b>{p_emoji35}بدون فیلتر، قطعی و کندی {p_emoji34}  </b>\n"
        "<b>{p_emoji33} مناسب بازی | {p_emoji32} استریم | {p_emoji31}دانلود سریع </b>\n"
        "<b>{p_emoji30} چت جی بی تی و... هم کامل اوکیه با سرورامون{p_emoji29}</b>\n"
        "<b>{p_emoji28} دارای لینک ساب جهت دیدن حجم {p_emoji27}</b>\n"
        "<b>{p_emoji26}و تا آخرین مگابایت پشتیبانیش با خودمه {p_emoji25}</b>\n"
        "<b>                                       یعنی @TS_MMD10 {p_emoji0}</b>\n\n\n"
        "لطفا نوع پنل مورد نظر خود را برای ساخت کانفیگ انتخاب کنید:"
        ),
        parse_mode="HTML",
        reply_markup=kb
        )
    
    await callback.answer()
    





@dp.callback_query(F.data == "panel1")
async def handle_menu_panel1(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # تشخیص نوع کاربر
    user_type = "partner" if query.is_partner(user_id) else "normal"
    
    # دریافت قیمت پایه 1 گیگ
    base_price = query.get_price(1, '1GIG', user_type) // 1000
    
    # لیست حجم‌ها
    sizes = ['1GIG', '10GIG', '30GIG', '60GIG', '100GIG', '200GIG']
    size_names = ['1 گیگ', '10 گیگ', '30 گیگ', '60 گیگ', '100 گیگ', '200 گیگ']
    
    # دریافت قیمت‌ها و محاسبه خودکار
    prices = {}
    for size in sizes:
        price = query.get_price(1, size, user_type) // 1000
        
        # اگر قیمت 0 بود یا وجود نداشت، از قیمت پایه محاسبه کن
        if price == 0:
            # استخراج عدد حجم (مثلاً 2GIG -> 2)
            size_num = int(size.replace('GIG', ''))
            price = base_price * size_num
        
        prices[size] = price


    

    
    # متن بر اساس نوع کاربر
    user_type_text = "👥 همکار" if user_type == "partner" else "👤 کاربر عادی"
    
    # انتخاب حجم اشتراک پنل1
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{prices['1GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_1gig"),
             InlineKeyboardButton(text=f"1 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_1gig")],
            [InlineKeyboardButton(text=f"{prices['10GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_10gig"),
             InlineKeyboardButton(text=f"10 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_10gig")],
            [InlineKeyboardButton(text=f"{prices['30GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_30gig"),
             InlineKeyboardButton(text=f"30 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_30gig")],
            [InlineKeyboardButton(text=f"{prices['60GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_60gig"),
             InlineKeyboardButton(text=f"60 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_60gig")],
            [InlineKeyboardButton(text=f"{prices['100GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_100gig"),
             InlineKeyboardButton(text=f"100 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_100gig")],
            [InlineKeyboardButton(text=f"{prices['200GIG']:,}", icon_custom_emoji_id="5904668781673717548", callback_data="get_panel1_200gig"),
             InlineKeyboardButton(text=f"200 گیگ  ", icon_custom_emoji_id="5346267671065281783", callback_data="get_panel1_200gig")],
            [InlineKeyboardButton(text="حجم سفارشی(دلخواه)", icon_custom_emoji_id="5348224471050238603", callback_data="custom_volume", style="primary" )],
            [InlineKeyboardButton(text="بازگشت", icon_custom_emoji_id="5348027727188344540", callback_data="bay_sub", style="danger")]
        ]
    )
    
    text = (
        f"نوع کاربر:{user_type_text}\n\n"
        f"{{p_emoji20}} لطفا حجم اشتراک مورد نظر را انتخاب کنید:\n\n"
        f"برای حجم دلخواه میتونید از گزینه «{{p_emoji58}} حجم سفارشی(دلخواه)» استفاده کنید و حجم مورد نظرتون رو وارد کنید.\n\n"
        f"برای حجم سفارشی هم هرگیگ 20تومان حساب میشه و حداقل حجم قابل سفارش 1 گیگ هست."
    )

    await callback.message.edit_text(
        p(text),
        reply_markup=kb,
        parse_mode="HTML"
    )





# =========================================
# handle menu panel 1 (بعد از انتخاب حجم)
# =========================================
@dp.callback_query(F.data.startswith("get_panel1_"))
async def get_panel1_sub(callback: CallbackQuery):
    user_id = callback.from_user.id
    sub_size = callback.data.replace("get_panel1_", "")
    
    # تشخیص نوع کاربر
    user_type = "partner" if query.is_partner(user_id) else "normal"
    
    # دریافت قیمت
    price = query.get_price(1, sub_size.upper(), user_type)
    
    # اگر قیمت 0 بود، از قیمت پایه محاسبه کن
    if price == 0:
        base_price = query.get_price(1, '1GIG', user_type)
        size_num = int(sub_size.replace("gig", ""))
        price = base_price * size_num
        print(f"⚠️ قیمت {sub_size} ثبت نشده بود، محاسبه خودکار: {base_price} × {size_num} = {price}")
    
    # ذخیره اطلاعات خرید
    waiting_for_purchase[user_id] = {
        "panel": 1,
        "size": sub_size,
        "price": price,
        "user_type": user_type,
        "step": "payment_method"
    }
    
    # حذف کیبورد شیشه‌ای قبلی
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    # نمایش روش‌های پرداخت
    await show_payment_methods(callback.message, price, sub_size, user_type)
    await callback.answer()


# =========================================
# handle menu panel 2
# =========================================
@dp.callback_query(F.data.startswith("get_panel2_"))
async def get_panel2_sub(callback: CallbackQuery):
    user_id = callback.from_user.id
    sub_size = callback.data.replace("get_panel2_", "")
    
    # ✅ تشخیص نوع کاربر
    user_type = "partner" if query.is_partner(user_id) else "normal"
    
    # دریافت قیمت بر اساس نوع کاربر
    price = query.get_price(2, sub_size.upper(), user_type)
    
    # ذخیره اطلاعات خرید
    waiting_for_purchase[user_id] = {
        "panel": 2,
        "size": sub_size,
        "price": price,
        "user_type": user_type,  # ✅ اضافه شد
        "step": "payment_method"
    }
    
    # حذف کیبورد شیشه‌ای قبلی
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    # نمایش روش‌های پرداخت
    await show_payment_methods(callback.message, price, sub_size, user_type)
    await callback.answer()

# ============================================================
@dp.callback_query(F.data == "custom_volume")
async def custom_volume(callback: CallbackQuery, state: FSMContext):

    user_id = callback.from_user.id

    user_type = "partner" if query.is_partner(user_id) else "normal"

    await state.update_data(
        panel=1,
        user_type=user_type
    )

    await callback.answer()

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="panel1"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        "📦 حجم دلخواه را وارد کنید:\n\n"
        "حداقل: 1 گیگ\n"
        "حداکثر: 500 گیگ",
        reply_markup=kb
    )

    await state.set_state(CustomVolumeState.waiting_for_volume)

@dp.message(CustomVolumeState.waiting_for_volume)
async def custom_volume_received(message: Message, state: FSMContext):

    user_id = message.from_user.id

    try:
        volume = int(message.text.strip())

        if volume < 1 or volume > 500:
            return await message.answer(
                "❌ حجم باید بین 1 تا 500 گیگ باشد."
            )

        data = await state.get_data()

        panel = data.get("panel", 1)
        user_type = data.get("user_type", "normal")

        one_gb_price = query.get_price(
            panel,
            "1GIG",
            user_type
        )

        if not one_gb_price:
            await state.clear()
            return await message.answer(
                "❌ قیمت 1 گیگ در دیتابیس پیدا نشد."
            )
        
        print(
    f"panel={panel} | "
    f"user_type={user_type} | "
    f"one_gb_price={one_gb_price} | "
    f"volume={volume}"
)

        price = int(one_gb_price) * volume

        waiting_for_purchase[user_id] = {
            "price": price,
            "size": f"{volume}gig",
            "panel": panel,
            "user_type": user_type,
            "custom_volume": volume
        }

        await state.clear()

        await show_payment_methods(
            target=message,
            price=price,
            size_name=f"{volume}gig",
            user_type=user_type
        )

    except ValueError:
        await message.answer(
            "❌ فقط عدد وارد کنید."
        )

    except Exception as e:
        print(f"❌ custom_volume_received error: {e}")

        await state.clear()

        await message.answer(
            "❌ خطایی رخ داد."
        )


# ============================================================
#
#                  
#
# ============================================================


# =========================================
# نمایش روش‌های پرداخت
# =========================================
async def show_payment_methods(target, price=None, size_name=None, user_type="normal"):
    size_names = {
        '1gig': '1 گیگ', '10gig': '10 گیگ', '30gig': '30 گیگ',
        '60gig': '60 گیگ', '100gig': '100 گیگ', '200gig': '200 گیگ'
    }
    
    # ✅ بررسی اینکه price وجود دارد
    if price is None:
        await target.answer("❌ خطا: قیمت مشخص نیست!", parse_mode="HTML")
        return
    
    # اگر حجم سفارشی بود
    if size_name not in size_names:
        size_text = f"{size_name.replace('gig', '')} گیگ"
    else:
        size_text = size_names.get(size_name, size_name)
    
    user_type_text = "همکار" if user_type == "partner" else "کاربر عادی"
    
    # ✅ بررسی مبلغ خرید برای همکارها
    is_partner = (user_type == "partner")
    
    # ✅ دریافت حداقل مبلغ از تنظیمات
    min_partner_deposit_str = query.get_setting("min_partner_deposit")
    if min_partner_deposit_str and min_partner_deposit_str.isdigit():
        min_amount_required = int(min_partner_deposit_str)
    else:
        min_amount_required = 300000  # مقدار پیش‌فرض 300 هزار تومان
    
    # ✅ تصحیح قیمت اگر خیلی بزرگ باشد
    if price > 100000000:  # بیش از 100 میلیون تومان
        price = price 
        print(f"⚠️ قیمت تصحیح شد: {price}")

    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "none")
    
    # ساخت دکمه‌های پرداخت
    buttons = []
    
    # دکمه کیف پول (همیشه فعال)
    buttons.append([InlineKeyboardButton(text="پرداخت با کیف پول",icon_custom_emoji_id="5348392971207194994", callback_data="pay_with_wallet", style="success")])
    
    # ✅ دکمه کارت به کارت - برای همکارها اگر مبلغ کمتر از 1 میلیون باشد، غیرفعال می‌شود
    if is_partner and price < min_amount_required:
        buttons.append([InlineKeyboardButton(text=f"کارت به کارت (حداقل مبلغ {min_partner_deposit:,} تومان)",icon_custom_emoji_id="5911101139444567404", callback_data="off_partner", style="danger")])
    else:
        buttons.append([InlineKeyboardButton(text="کارت به کارت",icon_custom_emoji_id="5911101139444567404", callback_data="pay_with_card", style="success")])
    
    buttons.append([InlineKeyboardButton(text="پرداخت تتراپی(به زودی)",icon_custom_emoji_id="5348191451341668809",style="primary" , callback_data="none")])
    buttons.append([InlineKeyboardButton(text="بازگشت", icon_custom_emoji_id="5348027727188344540", callback_data="panel1", style="danger")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    # دریافت user_id و موجودی
    if hasattr(target, 'message') and hasattr(target.message, 'chat'):
        user_id = target.message.chat.id
        wallet = query.get_wallet(user_id)
        
        if wallet >= price:
            text = (
                f"{{p_emoji54}} <b>سبد خرید</b>\n\n"
                f"{{p_emoji57}} نوع کاربر: {user_type_text}\n"
                f"{{p_emoji56}} اشتراک: {size_text}\n"
                f"{{p_emoji42}} مبلغ: {price:,} تومان\n\n"
                f"{{p_emoji42}} موجودی کیف پول: `{wallet:,}` تومان\n\n"
                f"لطفاً روش پرداخت خود را انتخاب کنید:"
            )
        else:
            text = (
                f"{{p_emoji54}} <b>سبد خرید</b>\n\n"
                f"{{p_emoji55}} نوع کاربر: {user_type_text}\n"
                f"{{p_emoji56}} اشتراک: {size_text}\n"
                f"{{p_emoji42}} مبلغ: {price:,} تومان\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"{{p_emoji53}} **موجودی کیف پول شما کافی نیست!**\n\n"
                f"{{p_emoji42}} موجودی: `{wallet:,}` تومان\n"
                f"{{p_emoji42}} مبلغ نیاز: `{price:,}` تومان\n"
                f" کمبود: `{price - wallet:,}` تومان\n\n"
                f"لطفاً روش پرداخت خود را انتخاب کنید:"
            )
    else:
        text = (
            f"{{p_emoji54}} <b>سبد خرید</b>\n\n"
            f"{{p_emoji55}} نوع کاربر: {user_type_text}\n"
            f"{{p_emoji56}} اشتراک: {size_text}\n"
            f"{{p_emoji42}} مبلغ: {price:,} تومان\n\n"
            f"لطفاً روش پرداخت خود را انتخاب کنید:"
        )
    
    # ✅ ارسال پیام
    try:
        await target.edit_text(
            p(text),
            reply_markup=kb,
            parse_mode="HTML"
        )
    except:
        await target.answer(
            p(text),
            reply_markup=kb,
            parse_mode="HTML"
    )


# =========================================
# پرداخت با کیف پول
# =========================================
@dp.callback_query(F.data == "pay_with_wallet")
async def pay_with_wallet(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    
    if user_id not in waiting_for_purchase:
        return await callback.message.answer("❌ خطا! لطفاً دوباره تلاش کنید.", parse_mode="HTML")
    
    data = waiting_for_purchase[user_id]
    price = data["price"]
    panel = data["panel"]
    size = data["size"]
    user_type = data.get("user_type", "normal")
    
    wallet = query.get_wallet(user_id)
    if wallet < price:
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_main_payment", style="danger")]])
        await callback.message.edit_text(f"❌ موجودی کیف پول کافی نیست!\nموجودی: {wallet:,} تومان\nمبلغ نیاز: {price:,} تومان", reply_markup=kb, parse_mode="HTML")
        return
    
    # کم کردن از کیف پول
    query.add_wallet(user_id, -price)
    
    # دریافت نام کاربری تلگرام
    telegram_username = ""
    try:
        user_info = await bot.get_chat(user_id)
        telegram_username = user_info.username or ""
    except:
        pass
    
    # تبدیل حجم به گیگابایت
    try:
        data_limit_gb = int(size.replace("gig", ""))
    except:
        data_limit_gb = 1
    
    # ساخت اشتراک در پنل
    result = await query.create_user(user_id, telegram_username, data_limit_gb)
    
    if not result:
        query.add_wallet(user_id, price)
        await callback.message.answer("❌ خطا در ساخت اشتراک در پنل! موجودی شما برگشت داده شد.", parse_mode="HTML")
        waiting_for_purchase.pop(user_id, None)
        return
    
    # استخراج اطلاعات
    sub_link = result.get("sub_link")
    panel_username = result.get("panel_username")  # ✅ اسم اشتراک در پنل
    
    if not sub_link or not panel_username:
        query.add_wallet(user_id, price)
        await callback.message.answer("❌ اطلاعات اشتراک دریافت نشد!", parse_mode="HTML")
        waiting_for_purchase.pop(user_id, None)
        return
    
    # ذخیره در دیتابیس با panel_username
    size_names = {'1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ', '4gig': '4 گیگ', '5gig': '5 گیگ',
                  '10gig': '10 گیگ', '30gig': '30 گیگ', '60gig': '60 گیگ', '100gig': '100 گیگ', '200gig': '200 گیگ'}
    
    success, sub_name = query.add_user_subscription(
        user_id=user_id,
        username=telegram_username,
        panel=panel,
        size=size,
        sub_link=sub_link,  # این رو هم ذخیره می‌کنیم ولی اصلی نیست
        config=sub_link,
        price=price,
        expiry_days=30,
        user_type=user_type,
        panel_username=panel_username
    )
    
    # دریافت ID اشتراک جدید
    conn = psycopg2.connect(query.data_users)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    new_sub_id = row[0] if row else None
    
    # ثبت فاکتور
    invoice_id = query.add_invoice(
        user_id=user_id,
        username=telegram_username,
        amount=price,
        payment_method="wallet",
        subscription_id=new_sub_id,
        invoice_type='subscription'
    ) if success else None
    
    # ✅ دکمه مدیریت اشتراک با sub_id جدید
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}", style="primary")]
        ]
    )
    
    # حذف پیام قبلی
    try:
        await callback.message.delete()
    except:
        pass
    
    # ارسال پیام موفقیت با دکمه مدیریت
    text = (
        f"✅ <b>پرداخت موفق!</b>\n\n"
        f"📛 <b>نام اشتراک:</b> <code>{sub_name}</code>\n"
        f"📦 اشتراک: {size_names.get(size, size)}\n"
        f"💰 مبلغ پرداختی: {price:,} تومان\n"
        f"🧾 کد فاکتور: <code>{invoice_id}</code>\n"
        f"💰 موجودی باقی‌مانده: {wallet - price:,} تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 <b>لینک اشتراک (ساب):</b>\n"
        f"<code>{sub_link}</code>\n\n"
        f"📌 روی لینک ضربه بزنید و کپی کنید.\n"
        f"از خرید شما متشکریم!"
    )
    
    await callback.message.answer(text, reply_markup=kb, parse_mode="HTML")
    waiting_for_purchase.pop(user_id, None)



    

# =========================================
# پرداخت با کارت به کارت (بدون دریافت مبلغ)
# =========================================
@dp.callback_query(F.data == "pay_with_card")
async def pay_with_card_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id not in waiting_for_purchase:
        return await callback.answer("❌ خطا! لطفاً دوباره تلاش کنید.", show_alert=True)
    
    data = waiting_for_purchase[user_id]
    price = data["price"]
    size = data["size"]
    panel = data["panel"]
    user_type = data.get("user_type", "normal")
    
    # ✅ بررسی برای همکارها - اگر مبلغ کمتر از 1 میلیون باشد
    is_partner = (user_type == "partner")
    card_number = query.get_setting("card_number") or "none"
    card_owner = query.get_setting("card_owner") or "none"
    min_partner_deposit_str = query.get_setting("min_partner_deposit")
    if min_partner_deposit_str and min_partner_deposit_str.isdigit():
        min_partner_deposit = int(min_partner_deposit_str)
    else:
        min_partner_deposit = 300000  # مقدار پیش‌فرض
    
    if is_partner and price < min_partner_deposit:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="پرداخت با کیف پول", callback_data="pay_with_wallet", style="success")],
                [InlineKeyboardButton(text="بازگشت", icon_custom_emoji_id="5348027727188344540", style="danger",callback_data="back_to_main_payment")]
            ]
        )
        
        await callback.message.edit_text(
            f"❌ **همکار گرامی، شما نمی‌توانید با کارت به کارت خرید کنید!**\n\n"
            f"💰 مبلغ خرید: `{price:,}` تومان\n"
            f"💰 حداقل مبلغ برای استفاده از کارت به کارت: {min_partner_deposit:,} تومان\n\n"
            f"⚠️ **دلیل:**\n"
            f"همکاران برای خرید با کارت به کارت، حداقل مبلغ خرید باید {min_partner_deposit:,} تومان باشد.\n\n"
            f"✅ لطفاً از روش **پرداخت با کیف پول** استفاده کنید یا مبلغ خرید را افزایش دهید.",
            reply_markup=kb,
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    
    # بررسی VIP بودن برای کارت به کارت
    if not query.is_vip(user_id):
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⭐ درخواست عضویت VIP", callback_data="request_vip", style="primary")],
                [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_main_payment", style="danger")]
            ]
        )
        
        await callback.message.edit_text(
            "❌ **پرداخت کارت به کارت فقط برای کاربران VIP فعال است!**\n\n"
            "برای استفاده از این روش پرداخت، لطفاً درخواست عضویت VIP را ثبت کنید.",
            reply_markup=kb,
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    
    # ادامه کد قبلی (خرید با کارت به کارت)
    # ...
    
    # بررسی VIP بودن برای کارت به کارت
    if not query.is_vip(user_id):
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⭐ درخواست عضویت VIP", callback_data="request_vip", style="primary")],
                [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_main_payment", style="danger")]
            ]
        )
        
        await callback.message.edit_text(
            "❌ **پرداخت کارت به کارت فقط برای کاربران VIP فعال است!**\n\n"
            "برای استفاده از این روش پرداخت، لطفاً درخواست عضویت VIP را ثبت کنید.",
            reply_markup=kb,
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    
    # ادامه کد قبلی (خرید با کارت به کارت)
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    back_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="بازگشت به منوی اصلی", style="danger")]
        ],
        resize_keyboard=True
    )
    
    size_names = {
        '1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ',
        '4gig': '4 گیگ', '5gig': '5 گیگ', '10gig': '10 گیگ'
    }

    user_payments[user_id] = amount = price

    copy_amount = f"{amount}0"  # یا f"{amount}0"
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="کپی مبلغ به ریال",  copy_text={"text": copy_amount}),
                InlineKeyboardButton(text="کپی شماره کارت",  copy_text={"text": card_number}),
             ]])

    card_number_1 = query.format_card_number(card_number)
    
    text = (
        f"💳 **پرداخت کارت به کارت**\n\n"
        f"📦 اشتراک: {size_names.get(size, size)}\n"
        f"💰 **مبلغ قابل پرداخت:** {price:,} تومان\n\n"
        f"💳 **شماره کارت جهت واریز:**\n"
        f"▶ `{card_number_1}`\n"
        f"👤 **به‌نام:** {card_owner}\n\n"
        f"📋 **مرحله نهایی:**\n"
        f"لطفاً مبلغ دقیق {price:,} تومان را به کارت فوق واریز نموده و سپس تصویر واضح فیش بانکی (رسید پرداخت) خود را همینجا ارسال کنید.\n\n"
        f"⚠️ توجه: پس از ارسال فیش، لطفاً منتظر تایید ادمین باشید."
    )
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(text, reply_markup=inline_kb, parse_mode="Markdown")
    await callback.message.answer("برای بازگشت از دکمه زیر استفاده کنید:", reply_markup=back_kb)
    await callback.answer()



@dp.callback_query(F.data == "off_partner")
async def off_partner(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # بررسی وجود کاربر در waiting_for_purchase
    if user_id not in waiting_for_purchase:
        return await callback.answer("❌ خطا! لطفاً دوباره تلاش کنید.", show_alert=True)
    
    data = waiting_for_purchase[user_id]
    price = data["price"]
    size = data.get("size", "")
    user_type = data.get("user_type", "normal")
    
    kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="پرداخت با کیف پول", callback_data="pay_with_wallet", style="success")],
                [InlineKeyboardButton(text="افزایش موجودی",icon_custom_emoji_id="5397916757333654639",callback_data="wallet_charge", style="success")],
                [InlineKeyboardButton(text="بازگشت", callback_data="back_to_main_payment", icon_custom_emoji_id="5348027727188344540", style="danger")],
            ]
        )

    
    # تعریف size_names برای نمایش
    size_names = {
        '1gig': '1 گیگ',
        '2gig': '2 گیگ',
        '3gig': '3 گیگ',
        '4gig': '4 گیگ',
        '5gig': '5 گیگ',
        '10gig': '10 گیگ'
    }
    size_text = size_names.get(size, size)
    
    text = (
        f"❌ <b>همکار گرامی، شما نمی‌توانید با کارت به کارت مبلغ کمتر از 1,000,000 تومان خرید کنید!</b>\n\n"
        f"📦 اشتراک: {size_text}\n"
        f"💰 مبلغ خرید: <code>{price:,}</code> تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ <b>راه‌های پیش رو:</b>\n\n"
        f"1️⃣ <b>پرداخت با کیف پول</b>\n"
        f"   • اگر موجودی کیف پول شما کافی است، می‌توانید با کیف پول خرید کنید\n\n"
        f"2️⃣ <b>افزایش موجودی</b>\n"
        f"   • با افزایش موجودی کیف پول خود به بالای 1,000,000 تومان، می‌توانید از روش پرداخت با کیف پول استفاده کنید\n\n"
        f"3️⃣ <b>افزایش مبلغ خرید</b>\n"
        f"   • سبد خرید خود را به مبالغ بالای 1,000,000 تومان برسانید\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ توجه: همکاران برای استفاده از روش کارت به کارت، حداقل مبلغ خرید باید 1,000,000 تومان باشد."
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


# ==================================================================
# تایید پرداخت کارت به کارت توسط ادمین
# ==================================================================

@dp.callback_query(F.data.startswith("confirm_sub_payment_"))
async def confirm_sub_payment_callback(callback: CallbackQuery):
    """تایید پرداخت برای خرید اشتراک (کارت به کارت)"""
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!")
    
    parts = callback.data.split("_")
    if len(parts) >= 4:
        user_id = int(parts[3])
        amount = int(parts[4])
        
        purchase_data = waiting_for_purchase.get(user_id)
        if not purchase_data:
            await callback.answer("⚠️ اطلاعات خرید یافت نشد!", show_alert=True)
            return
        
        panel = purchase_data["panel"]
        size = purchase_data["size"]
        user_type = purchase_data.get("user_type", "normal")
        
        telegram_username = ""
        try:
            user_info = await bot.get_chat(user_id)
            telegram_username = user_info.username or ""
        except:
            pass
        
        try:
            data_limit_gb = int(size.replace("gig", ""))
        except:
            data_limit_gb = 1
        
        # ساخت اشتراک در پنل
        result = await create_user(user_id, telegram_username, data_limit_gb)
        
        if not result:
            await callback.message.edit_caption(
                caption=f"❌ خطا در ساخت اشتراک!\n\n👤 کاربر: {user_id}\n💰 مبلغ: {amount:,} تومان",
                parse_mode="HTML"
            )
            await callback.answer("❌ خطا در ساخت اشتراک!", show_alert=True)
            return
        
        sub_link = result.get("sub_link")
        panel_username = result.get("panel_username")  # ✅ اسم اشتراک در پنل
        
        if not sub_link or not panel_username:
            await callback.message.edit_caption(
                caption=f"❌ اطلاعات اشتراک دریافت نشد!\n\n👤 کاربر: {user_id}\n💰 مبلغ: {amount:,} تومان",
                parse_mode="HTML"
            )
            await callback.answer("❌ اطلاعات اشتراک دریافت نشد!", show_alert=True)
            return
        
        size_names = {'1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ', '4gig': '4 گیگ', '5gig': '5 گیگ',
                      '10gig': '10 گیگ', '30gig': '30 گیگ', '60gig': '60 گیگ', '100gig': '100 گیگ', '200gig': '200 گیگ'}
        
        success, sub_name = query.add_user_subscription(
            user_id=user_id,
            username=telegram_username,
            panel=panel,
            size=size,
            sub_link=sub_link,
            config=sub_link,
            price=amount,
            expiry_days=30,
            user_type=user_type,
            panel_username=panel_username  # ✅ ذخیره نام کاربری پنل
        )
        
        # دریافت ID اشتراک جدید
        conn = psycopg2.connect(query.data_users)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        row = cursor.fetchone()
        conn.close()
        new_sub_id = row[0] if row else None
        
        invoice_id = query.add_invoice(
            user_id=user_id,
            username=telegram_username,
            amount=amount,
            payment_method="card_to_card",
            subscription_id=new_sub_id,
            invoice_type='subscription'
        ) if success else None
        
        # ✅ دکمه مدیریت اشتراک
        user_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}", style="primary")]
            ]
        )
        
        # ارسال پیام به کاربر
        text = (
            f"✅ <b>پرداخت شما تایید شد!</b>\n\n"
            f"📛 <b>نام اشتراک:</b> <code>{sub_name}</code>\n"
            f"📦 اشتراک: {size_names.get(size, size)}\n"
            f"💰 مبلغ: {amount:,} تومان\n"
            f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>لینک اشتراک (ساب):</b>\n"
            f"<code>{sub_link}</code>\n\n"
            f"📌 روی لینک ضربه بزنید و کپی کنید.\n"
            f"از اعتماد شما سپاسگزاریم!"
        )
        
        await bot.send_message(user_id, text, reply_markup=user_kb, parse_mode="HTML")
        
        waiting_for_purchase.pop(user_id, None)
        user_payments.pop(user_id, None)
        
        # ✅ ویرایش پیام در کانال با دکمه تایید
        admin_ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ پرداخت تایید شد - اشتراک ساخته شد", callback_data="none", style="success")]
            ]
        )
        
        await callback.message.edit_caption(
            caption=f"✅ **پرداخت تایید شد!**\n\n"
                    f"👤 کاربر: <code>{user_id}</code>\n"
                    f"💰 مبلغ: {amount:,} تومان\n"
                    f"📦 اشتراک: {size_names.get(size, size)}\n"
                    f"📛 نام در پنل: <code>{panel_username}</code>\n\n"
                    f"✅ اشتراک ساخته شد و برای کاربر ارسال گردید.",
            reply_markup=admin_ikb,
            parse_mode="HTML"
        )
        
        await callback.answer("✅ پرداخت تایید شد!", show_alert=True)


# ================== هندلر پرداخت اشتراک با تترا ==================
@dp.callback_query(F.data == "pay_tetra_sub")
async def tetra_subscription_payment(callback: CallbackQuery, state: FSMContext):
    """پرداخت اشتراک با درگاه تترا (بدون دریافت مبلغ از کاربر)"""
    await callback.answer()
    
    user_id = callback.from_user.id
    
    # بررسی وجود اطلاعات خرید
    if user_id not in waiting_for_purchase:
        return await callback.message.answer("❌ خطا! لطفاً دوباره تلاش کنید.", parse_mode="HTML")
    
    data = waiting_for_purchase[user_id]
    price = data["price"]
    size = data["size"]
    panel = data["panel"]
    user_type = data.get("user_type", "normal")
    
    # ✅ بررسی مبلغ برای همکارها
    is_partner = (user_type == "partner")
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "300000")
    
    # ✅ ذخیره اطلاعات در state برای مرحله بعد
    await state.update_data(
        payment_type="subscription",
        price=price,
        size=size,
        panel=panel,
        user_type=user_type,
        is_partner=is_partner
    )
    
    # حذف کیبورد قبلی
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    # ذخیره اطلاعات برای بررسی بعدی
    tetra_payments[user_id] = {
        "status": True,
        "is_partner": is_partner,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id,
        "payment_type": "subscription",  # ✅ مشخص کردن نوع پرداخت
        "subscription_data": data        # ✅ ذخیره اطلاعات اشتراک
    }
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_main_payment")]
        ]
    )
    
    # نمایش پیام تأیید (نیازی به دریافت مبلغ نیست چون مبلغ مشخص است)
    text = (
        f"💳 **پرداخت اشتراک با درگاه آنلاین تترا**\n\n"
        f"📦 اشتراک: {size}\n"
        f"💰 مبلغ قابل پرداخت: {price:,} تومان\n\n"
        f"آیا برای پرداخت {price:,} تومان آماده هستید؟"
    )
    
    kb_confirm = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ بله، پرداخت", callback_data=f"tetra_sub_confirm_{price}")],
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="back_to_main_payment")]
        ]
    )
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(text, reply_markup=kb_confirm, parse_mode="HTML")


@dp.callback_query(F.data.startswith("tetra_sub_confirm_"))
async def tetra_subscription_confirm(callback: CallbackQuery, state: FSMContext):
    """تأیید و ساخت فاکتور تترا برای خرید اشتراک"""
    await callback.answer()
    
    user_id = callback.from_user.id
    price_toman = int(callback.data.replace("tetra_sub_confirm_", ""))
    
    # دریافت اطلاعات از state
    data = await state.get_data()
    
    # تولید Hash_id یکتا
    hash_id = f"tetra_sub_{user_id}_{uuid.uuid4().hex[:8]}"
    
    # ✅ ساخت فاکتور (تابع خودش تومان را به ریال تبدیل می‌کند)
    result = create_tetra_invoice(price_toman, hash_id)
    
    if not result or result.get("status") != "100":
        await callback.message.answer(
            "❌ خطا در ایجاد فاکتور!\n"
            "لطفا چند لحظه دیگر تلاش کنید.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت به سبد خرید", callback_data="back_to_main_payment")]
                ]
            )
        )
        return
    
    authority = result.get("Authority")
    payment_url = result.get("payment_url_bot") or result.get("payment_url_web")
    tracking_id = result.get("tracking_id")
    
    # ذخیره اطلاعات پرداخت
    tetra_payments[user_id] = {
        "amount_toman": price_toman,  # ✅ ذخیره به تومان
        "hash_id": hash_id,
        "authority": authority,
        "tracking_id": tracking_id,
        "payment_type": "subscription",
        "subscription_data": data
    }
    
    # ساخت کیبورد اینلاین برای پرداخت
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 پرداخت آنلاین", url=payment_url)],
            [InlineKeyboardButton(text="✅ تأیید پرداخت اشتراک", callback_data=f"tetra_sub_verify_{authority}")],
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="tetra_cancel_sub")]
        ]
    )
    
    text = (
        f"🧾 **پیش‌فاکتور خرید اشتراک**\n\n"
        f"📦 اشتراک: {data.get('size', 'نامشخص')}\n"
        f"💰 مبلغ قابل پرداخت: {price_toman:,} تومان\n"
        f"🆔 کد پیگیری: {tracking_id}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📌 **مراحل پرداخت:**\n"
        f"1️⃣ روی دکمه «پرداخت آنلاین» کلیک کنید\n"
        f"2️⃣ در صفحه باز شده، پرداخت را انجام دهید\n"
        f"3️⃣ پس از پرداخت موفق، روی دکمه «تأیید پرداخت اشتراک» کلیک کنید\n\n"
        f"⚠️ توجه: حتماً پس از پرداخت موفق، دکمه تأیید را بزنید."
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")


# ================== اصلاح هندلر تایید پرداخت تترا ==================
@dp.callback_query(F.data.startswith("tetra_sub_verify_"))
async def tetra_subscription_verify(callback: CallbackQuery):
    """تأیید پرداخت اشتراک تترا و ساخت اشتراک"""
    await callback.answer()
    
    user_id = callback.from_user.id
    authority = callback.data.replace("tetra_sub_verify_", "")
    
    # دریافت اطلاعات پرداخت
    payment_data = tetra_payments.get(user_id)
    
    if not payment_data or payment_data.get("authority") != authority:
        await callback.message.answer(
            "❌ اطلاعات پرداخت یافت نشد!\n"
            "لطفا دوباره تلاش کنید."
        )
        return
    
    # ✅ نمایش پیام در حال بررسی
    loading_msg = await callback.message.answer("⏳ در حال بررسی وضعیت پرداخت... لطفاً صبر کنید.")
    
    # ✅ چند بار تلاش برای تایید پرداخت (با فاصله زمانی)
    verify_result = None
    for attempt in range(5):  # 5 بار تلاش
        try:
            # تأیید پرداخت در تترا
            result = await verify_tetra_payment_with_retry(authority)
            if result and result.get("status") == "100":
                verify_result = result
                break
        except Exception as e:
            print(f"تلاش {attempt + 1} ناموفق: {e}")
        
        if attempt < 4:  # اگر آخرین تلاش نیست، صبر کن
            await asyncio.sleep(2)  # 2 ثانیه صبر کن
    
    # حذف پیام در حال بررسی
    try:
        await loading_msg.delete()
    except:
        pass
    
    if not verify_result:
        await callback.message.answer(
            "⚠️ **وضعیت پرداخت نامشخص است!**\n\n"
            "احتمالاً پرداخت شما با موفقیت انجام شده اما سیستم تأیید خودکار کار نمی‌کند.\n\n"
            "📌 **لطفاً مراحل زیر را انجام دهید:**\n"
            "1️⃣ از صفحه پرداخت عکس بگیرید\n"
            "2️⃣ به پشتیبانی ارسال کنید\n"
            "3️⃣ کد پیگیری را به ادمین بدهید\n\n"
            f"🆔 کد پیگیری: `{payment_data.get('tracking_id', 'نامشخص')}`\n\n"
            "✅ ادمین پس از بررسی، اشتراک شما را فعال خواهد کرد.",
            parse_mode="HTML"
        )
        
        # ارسال نوتیفیکیشن به کانال ادمین‌ها
        admin_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ تایید پرداخت و ساخت اشتراک", callback_data=f"admin_verify_tetra_{user_id}_{authority}")],
                [InlineKeyboardButton(text="❌ رد پرداخت", callback_data=f"admin_reject_tetra_{user_id}")]
            ]
        )
        
        await bot.send_message(
            chat_id=CHANNEL_PAY,
            text=f"⚠️ **پرداخت تترا نیاز به بررسی دستی دارد!**\n\n"
                 f"👤 کاربر: `{user_id}`\n"
                 f"💰 مبلغ: {payment_data.get('amount_toman', 0):,} تومان\n"
                 f"🆔 کد پیگیری: `{payment_data.get('tracking_id', 'نامشخص')}`\n"
                 f"🔑 Authority: `{authority}`\n\n"
                 f"لطفاً وضعیت پرداخت را بررسی کنید.",
            reply_markup=admin_kb,
            parse_mode="HTML"
        )
        return
    
    if verify_result.get("status") == "100":
        # پرداخت موفق - ادامه کد قبلی
        amount_toman = payment_data.get("amount_toman", 0)
        
        # دریافت اطلاعات خرید از waiting_for_purchase
        purchase_data = waiting_for_purchase.get(user_id)
        
        if not purchase_data:
            await callback.message.answer("❌ اطلاعات خرید یافت نشد!")
            tetra_payments.pop(user_id, None)
            return
        
        panel = purchase_data["panel"]
        size = purchase_data["size"]
        user_type = purchase_data.get("user_type", "normal")
        
        # دریافت نام کاربری تلگرام
        telegram_username = callback.from_user.username or ""
        
        # تبدیل حجم به گیگابایت
        try:
            data_limit_gb = int(size.replace("gig", ""))
        except:
            data_limit_gb = 1
        
        # ساخت اشتراک در پنل
        result = await query.create_user(user_id, telegram_username, data_limit_gb)
        
        if not result:
            await callback.message.answer("❌ خطا در ساخت اشتراک در پنل!")
            tetra_payments.pop(user_id, None)
            return
        
        sub_link = result.get("sub_link")
        panel_username = result.get("panel_username")
        
        if not sub_link or not panel_username:
            await callback.message.answer("❌ اطلاعات اشتراک دریافت نشد!")
            tetra_payments.pop(user_id, None)
            return
        
        # ذخیره در دیتابیس
        size_names = {'1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ', '4gig': '4 گیگ', '5gig': '5 گیگ',
                      '10gig': '10 گیگ', '30gig': '30 گیگ', '60gig': '60 گیگ', '100gig': '100 گیگ', '200gig': '200 گیگ'}
        
        success, sub_name = query.add_user_subscription(
            user_id=user_id,
            username=telegram_username,
            panel=panel,
            size=size,
            sub_link=sub_link,
            config=sub_link,
            price=amount_toman,
            expiry_days=30,
            user_type=user_type,
            panel_username=panel_username
        )
        
        # دریافت ID اشتراک جدید
        import sqlite3
        conn = sqlite3.connect(query.data_users)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        row = cursor.fetchone()
        conn.close()
        new_sub_id = row[0] if row else None
        
        # ثبت فاکتور
        invoice_id = query.add_invoice(
            user_id=user_id,
            username=telegram_username,
            amount=amount_toman,
            payment_method="tetra",
            subscription_id=new_sub_id,
            invoice_type='subscription'
        ) if success else None
        
        # دکمه مدیریت اشتراک
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}")]
            ]
        )
        
        # ارسال پیام موفقیت
        text = (
            f"✅ **پرداخت موفق! اشتراک شما فعال شد.**\n\n"
            f"📛 **نام اشتراک:** <code>{sub_name}</code>\n"
            f"📦 اشتراک: {size_names.get(size, size)}\n"
            f"💰 مبلغ پرداختی: {amount_toman:,} تومان\n"
            f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔗 **لینک اشتراک (ساب):**\n"
            f"<code>{sub_link}</code>\n\n"
            f"📌 روی لینک ضربه بزنید و کپی کنید."
        )
        
        await callback.message.answer(text, reply_markup=kb, parse_mode="HTML")
        
        # پاک کردن اطلاعات
        waiting_for_purchase.pop(user_id, None)
        tetra_payments.pop(user_id, None)
        
        # حذف پیام قبلی
        try:
            await callback.message.delete()
        except:
            pass
        
    else:
        error_message = verify_result.get("message", "پرداخت ناموفق بود!")
        await callback.message.answer(
            f"❌ **پرداخت ناموفق!**\n\n"
            f"دلیل: {error_message}\n\n"
            f"لطفا دوباره تلاش کنید.",
            parse_mode="HTML"
        )


async def verify_tetra_payment_with_retry(authority: str) -> dict:
    """تأیید پرداخت در درگاه تترا با مدیریت خطا"""
    payload = {
        "ApiKey": TETRA_API_KEY,
        "authority": authority
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        # امتحان با آدرس‌های مختلف
        urls_to_try = [
            "https://tetra98.com/api/verify",
            "https://tetra98.ir/api/verify",
            "https://api.tetra98.com/verify"
        ]
        
        for url in urls_to_try:
            try:
                response = requests.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                if response.status_code == 200:
                    result = response.json()
                    if result.get("status") == 100 or result.get("status") == "100":
                        return result
            except:
                continue
        
        return None
        
    except Exception as e:
        print(f"❌ خطا در تأیید پرداخت تترا: {e}")
        return None


# ================== هندلر تایید دستی توسط ادمین ==================
@dp.callback_query(F.data.startswith("admin_verify_tetra_"))
async def admin_verify_tetra(callback: CallbackQuery):
    """تایید دستی پرداخت تترا توسط ادمین"""
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    parts = callback.data.split("_")
    user_id = int(parts[3])
    authority = parts[4] if len(parts) > 4 else ""
    
    # دریافت اطلاعات پرداخت
    payment_data = tetra_payments.get(user_id)
    
    if not payment_data:
        await callback.answer("⚠️ اطلاعات پرداخت یافت نشد!", show_alert=True)
        return
    
    amount_toman = payment_data.get("amount_toman", 0)
    
    # دریافت اطلاعات خرید
    purchase_data = waiting_for_purchase.get(user_id)
    
    if not purchase_data:
        await callback.message.answer("❌ اطلاعات خرید یافت نشد!")
        return
    
    panel = purchase_data["panel"]
    size = purchase_data["size"]
    user_type = purchase_data.get("user_type", "normal")
    
    # ساخت اشتراک در پنل
    telegram_username = ""
    try:
        user_info = await bot.get_chat(user_id)
        telegram_username = user_info.username or ""
    except:
        pass
    
    try:
        data_limit_gb = int(size.replace("gig", ""))
    except:
        data_limit_gb = 1
    
    result = await query.create_user(user_id, telegram_username, data_limit_gb)
    
    if not result:
        await callback.message.answer("❌ خطا در ساخت اشتراک در پنل!")
        return
    
    sub_link = result.get("sub_link")
    panel_username = result.get("panel_username")
    
    if not sub_link or not panel_username:
        await callback.message.answer("❌ اطلاعات اشتراک دریافت نشد!")
        return
    
    # ذخیره در دیتابیس
    size_names = {'1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ', '4gig': '4 گیگ', '5gig': '5 گیگ',
                  '10gig': '10 گیگ', '30gig': '30 گیگ', '60gig': '60 گیگ', '100gig': '100 گیگ', '200gig': '200 گیگ'}
    
    success, sub_name = query.add_user_subscription(
        user_id=user_id,
        username=telegram_username,
        panel=panel,
        size=size,
        sub_link=sub_link,
        config=sub_link,
        price=amount_toman,
        expiry_days=30,
        user_type=user_type,
        panel_username=panel_username
    )
    
    # دریافت ID اشتراک جدید
    import sqlite3
    conn = sqlite3.connect(query.data_users)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    new_sub_id = row[0] if row else None
    
    # دکمه مدیریت اشتراک برای کاربر
    user_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}")]
        ]
    )
    
    # ارسال پیام به کاربر
    text = (
        f"✅ **پرداخت شما تایید شد! اشتراک شما فعال شد.**\n\n"
        f"📛 **نام اشتراک:** <code>{sub_name}</code>\n"
        f"📦 اشتراک: {size_names.get(size, size)}\n"
        f"💰 مبلغ: {amount_toman:,} تومان\n\n"
        f"🔗 **لینک اشتراک (ساب):**\n"
        f"<code>{sub_link}</code>\n\n"
        f"📌 روی لینک ضربه بزنید و کپی کنید."
    )
    
    await bot.send_message(user_id, text, reply_markup=user_kb, parse_mode="HTML")
    
    # ویرایش پیام در کانال
    await callback.message.edit_text(
        f"✅ **پرداخت تترا تایید شد!**\n\n"
        f"👤 کاربر: `{user_id}`\n"
        f"💰 مبلغ: {amount_toman:,} تومان\n"
        f"🔑 Authority: `{authority}`\n\n"
        f"✅ اشتراک ساخته شد و برای کاربر ارسال گردید.\n"
        f"✅ تایید شده توسط: {callback.from_user.full_name}",
        parse_mode="HTML"
    )
    
    # پاک کردن اطلاعات
    waiting_for_purchase.pop(user_id, None)
    tetra_payments.pop(user_id, None)
    
    await callback.answer("✅ پرداخت تایید شد و اشتراک ساخته شد!", show_alert=True)


@dp.callback_query(F.data == "tetra_cancel_sub")
async def tetra_cancel_subscription(callback: CallbackQuery):
    """انصراف از پرداخت اشتراک تترا"""
    await callback.answer()
    
    user_id = callback.from_user.id
    
    # پاک کردن اطلاعات پرداخت
    tetra_payments.pop(user_id, None)
    
    # برگشت به روش‌های پرداخت
    purchase_data = waiting_for_purchase.get(user_id)
    if purchase_data:
        await show_payment_methods(callback.message, purchase_data["price"], purchase_data["size"], purchase_data.get("user_type", "normal"))
    else:
        await callback.message.answer(
            "❌ پرداخت لغو شد.",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="🏠 صفحه اصلی")]],
                resize_keyboard=True
            )
        )
    
    try:
        await callback.message.delete()
    except:
        pass


# =========================================
# بازگشت به روش‌های پرداخت (زمانی که موجودی کافی نیست)
# =========================================
@dp.callback_query(F.data == "back_to_main_payment")
async def back_to_main_payment(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id not in waiting_for_purchase:
        return await callback.answer("❌ خطا!", show_alert=True)
    
    data = waiting_for_purchase[user_id]
    price = data["price"]
    size = data["size"]
    user_type = data.get("user_type", "normal")  # ✅ دریافت user_type
    
    # نمایش مجدد روش‌های پرداخت با ارسال user_type
    await show_payment_methods(callback.message, price, size, user_type)
    await callback.answer()


# ===========================================================================================================================
# ================================================  افزایش موجودی  =========================================================
# ===========================================================================================================================


##### message Handle wallet

@dp.message(F.text == "افزایش موجودی")
@require_join
async def wallet_handler(message: Message):
    user_id = message.from_user.id
    wallet_amount = query.get_wallet(user_id)  # دریافت کیف پول کاربر
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="کارت به کارت(vip)",icon_custom_emoji_id="5346227465876423936",style="success" , callback_data="pay_cart")],
            [InlineKeyboardButton(text="پرداخت تتراپی(به زودی)",icon_custom_emoji_id="5348191451341668809",style="primary" , callback_data="none")]
])

    text = (
        f"{{p_emoji22}} موجودی: <code>{wallet_amount}</code> تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"روش‌های افزایش موجودی:\n\n"
        f"کارت به کارت:\n{{p_emoji18}} موجودی شما پس از تایید ادمین شارژ می‌شود.\n\n"
        f"{{p_emoji13}} پرداخت با درگاه تتراپی:\nدارای کارمزد اما شارژ به صورت آنی و خودکار انجام می‌شود.\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n لطفاً روش افزایش موجودی را انتخاب کنید:"
    )
    
    await message.answer(p(text),reply_markup=kb,parse_mode="HTML")


@dp.callback_query(F.data == "wallet_charge")
async def profile_wallet_charge(callback: CallbackQuery):
    user_id = callback.from_user.id
    wallet_amount = query.get_wallet(user_id)  # دریافت کیف پول کاربر
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="کارت به کارت(vip)",icon_custom_emoji_id="5346227465876423936",style="success" , callback_data="pay_cart")],
            [InlineKeyboardButton(text="پرداخت تتراپی(به زودی)",icon_custom_emoji_id="5348191451341668809",style="primary" , callback_data="none")]
])

    text = (
        f"{{p_emoji22}} موجودی: {wallet_amount} تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"روش‌های افزایش موجودی:\n\n"
        f"کارت به کارت:\n{{p_emoji18}} موجودی شما پس از تایید ادمین شارژ می‌شود.\n\n"
        f"{{p_emoji13}} پرداخت با درگاه تتراپی:\nدارای کارمزد اما شارژ به صورت آنی و خودکار انجام می‌شود.\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n لطفاً روش افزایش موجودی را انتخاب کنید:"
    )
    
    await callback.message.edit_text(p(text),reply_markup=kb,parse_mode="HTML")
    

@dp.callback_query(F.data == "profile_wallet_charge")
async def profile_wallet_charge(callback: CallbackQuery):
    user_id = callback.from_user.id
    wallet_amount = query.get_wallet(user_id)  # دریافت کیف پول کاربر
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="کارت به کارت(vip)",icon_custom_emoji_id="5346227465876423936",style="success" , callback_data="pay_cart")],
            [InlineKeyboardButton(text="پرداخت تتراپی(به زودی)",icon_custom_emoji_id="5348191451341668809",style="primary" , callback_data="none")],
            [InlineKeyboardButton(text="بازگشت",icon_custom_emoji_id="5348027727188344540",style="danger" , callback_data="profile")]
])

    text = (
        f"{{p_emoji22}} موجودی: {wallet_amount} تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"روش‌های افزایش موجودی:\n\n"
        f"کارت به کارت:\n{{p_emoji18}} موجودی شما پس از تایید ادمین شارژ می‌شود.\n\n"
        f"{{p_emoji13}} پرداخت با درگاه تتراپی:\nدارای کارمزد اما شارژ به صورت آنی و خودکار انجام می‌شود.\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n لطفاً روش افزایش موجودی را انتخاب کنید:"
    )
    
    await callback.message.edit_text(p(text),reply_markup=kb,parse_mode="HTML")


# ===========================================================================================================================
# ================================================  اشتراک تست  =========================================================
# ===========================================================================================================================

# این توابع را در ابتدای bot.py اضافه کنید (بعد از imports)
@dp.message(F.text == "اشتراک تست")
@require_join
async def buy_service(message: Message):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="tuunel تست | سرور تانل",icon_custom_emoji_id="5346024644635804737", callback_data="test_panel1", style="primary")],
            #[InlineKeyboardButton(text=" 420,000T | استارلینک ",icon_custom_emoji_id="5346024644635804737", callback_data="panel2")]
            ])

    await message.answer(
        p(
        "لطفا نوع پنل مورد نظر خود را برای ساخت اشتراک تست انتخاب کنید:"
        ),
        parse_mode="HTML",
        reply_markup=kb
        )

@dp.callback_query(F.data == "test_panel1")
async def get_test_panel1(callback: CallbackQuery):
    user_id = callback.from_user.id

    is_admin = query.is_admin(user_id)
    is_partner = query.is_partner(user_id)

    # ✅ اگر کاربر ادمین است، بدون محدودیت اشتراک تست بده
    if is_admin:
        # دریافت نام کاربری تلگرام
        telegram_username = callback.from_user.username or ""
        
        # ساخت اشتراک در پنل
        result = await query.create_test_user_in_panel(user_id, telegram_username)
        
        if not result:
            await callback.message.edit_text("❌ خطا در ساخت اشتراک تست!")
            return
        
        sub_link = result['sub_link']
        panel_username = result['panel_username']
        
        # ذخیره اشتراک در جدول کاربر
        username = callback.from_user.username or ""
        
        success, sub_name = query.add_user_subscription(
            user_id=user_id,
            username=username,
            panel=1,
            size="50mb",
            sub_link=sub_link,
            config=sub_link,
            price=0,
            expiry_days=7,
            user_type="test",
            panel_username=panel_username
        )
        
        if success:
            conn = query.connect_data_users()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
            row = cursor.fetchone()
            conn.close()
            new_sub_id = row[0] if row else None
            
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}")]
                ]
            )
            
            text = (
                f"🎁 **اشتراک تست شما فعال شد!**\n\n"
                f"📛 **نام اشتراک:** {sub_name}\n"
                f"📦 **حجم:** 50 مگابایت\n"
                f"📅 **اعتبار:** 7 روز\n"
                f"💰 **مبلغ:** رایگان\n\n"
                f"🔗 **لینک اشتراک (ساب):**\n"
                f"<code>{sub_link}</code>"
            )
            
            await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        else:
            await callback.message.edit_text("❌ خطا در فعال‌سازی اشتراک تست!")
        return
    
    # ========== ادامه کد برای کاربران عادی و همکار ==========
    if not is_admin:
        has_received = query.has_user_received_test_sub(user_id)
    else:
        has_received = False

        
    # ========== حالت 1: کاربر قبلاً دریافت کرده و همکار نیست ==========
    if has_received and not is_partner:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="خرید اشتراک",icon_custom_emoji_id="5377660214096974712",style="primary", callback_data="bay_sub")],
            ]
        )
        await callback.message.edit_text(
            "❌ <b>شما قبلاً اشتراک تست دریافت کرده‌اید!</b>\n\n"
            "هر کاربر عادی فقط یک بار می‌تواند اشتراک تست دریافت کند.\n"
            "برای خرید اشتراک، از بخش «خرید اشتراک» استفاده کنید.",
            reply_markup=kb,
            parse_mode="HTML"
        )
        return
    
    # ========== حالت 2: کاربر قبلاً دریافت کرده و همکار است ==========
    if has_received and is_partner:
        wallet = query.get_wallet(user_id)
        price = 500
        
        if wallet >= price:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="✅ پرداخت 5,000 تومان از کیف پول", callback_data="pay_test_subscription")],
                    [InlineKeyboardButton(text="🔙 انصراف", callback_data="back_to_main")]
                ]
            )
            
            await callback.message.edit_text(
                f"🎁 <b>اشتراک تست همکاران</b>\n\n"
                f"شما قبلاً یک بار اشتراک تست رایگان دریافت کرده‌اید.\n"
                f"همکاران گرامی می‌توانند با پرداخت <b>{price:,} تومان</b> از کیف پول،\n"
                f"یک اشتراک تست 50 مگابایت به مدت 7 روز دریافت کنند.\n\n"
                f"💰 موجودی کیف پول شما: <code>{wallet:,}</code> تومان\n\n"
                f"آیا مایل به پرداخت هستید؟",
                reply_markup=kb,
                parse_mode="HTML"
            )
        else:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data="wallet_charge")],
                    [InlineKeyboardButton(text="خرید اشتراک", callback_data="bay_sub")]
                ]
            )
            await callback.message.edit_text(
                f"❌ <b>موجودی کیف پول شما کافی نیست!</b>\n\n"
                f"💰 موجودی: <code>{wallet:,}</code> تومان\n"
                f"💰 مبلغ نیاز: <code>{price:,}</code> تومان\n"
                f"کمبود: <code>{price - wallet:,}</code> تومان\n\n"
                f"لطفاً ابتدا کیف پول خود را شارژ کنید یا از بخش خرید اشتراک اقدام نمایید.",
                reply_markup=kb,
                parse_mode="HTML"
            )
        return
    
    # ========== حالت 3: کاربر قبلاً دریافت نکرده (اشتراک تست رایگان) ==========
    
    # دریافت نام کاربری تلگرام
    telegram_username = ""
    try:
        user_info = await bot.get_chat(user_id)
        telegram_username = user_info.username or ""
    except:
        pass

    # ساخت اشتراک در پنل
    result = await query.create_test_user_in_panel(user_id, telegram_username)
    
    if not result:
        await callback.message.edit_text("❌ خطا در ساخت اشتراک تست!")
        return
    
    sub_link = result['sub_link']
    panel_username = result['panel_username']
    
    # ذخیره اشتراک در جدول کاربر
    username = callback.message.from_user.username or ""
    
    success, sub_name = query.add_user_subscription(
        user_id=user_id,
        username=username,
        panel=1,
        size="50mb",
        sub_link=sub_link,
        config=sub_link,
        price=0,
        expiry_days=7,
        user_type="test",
        panel_username=panel_username
    )
    
    if success:
        # ارسال پیام موفقیت
        text = (
            f"🎁 <b>اشتراک تست شما فعال شد!</b>\n\n"
            f"📛 <b>نام اشتراک:</b> {sub_name}\n"
            f"📦 <b>حجم:</b> 50 مگابایت\n"
            f"📅 <b>اعتبار:</b> 7 روز\n"
            f"💰 <b>مبلغ:</b> رایگان\n\n"
            f"🔗 <b>لینک اشتراک (ساب):</b>\n"
            f"<code>{sub_link}</code>\n\n"
            f"📌 روی لینک ضربه بزنید و کپی کنید."
        )

        # دریافت ID اشتراک جدید
        conn = query.connect_data_users()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        row = cursor.fetchone()
        conn.close()
        new_sub_id = row[0] if row else None
        
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}")]
            ]
        )
        
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await callback.message.edit_text("❌ خطا در فعال‌سازی اشتراک تست!")


@dp.callback_query(F.data == "pay_test_subscription")
async def pay_test_subscription(callback: CallbackQuery):
    await callback.answer()

    user_id = callback.from_user.id

    if not query.is_partner(user_id):
        await callback.message.answer("❌ این گزینه فقط برای همکاران است!")
        return

    price = 500
    wallet = query.get_wallet(user_id)

    if wallet < price:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data="wallet_charge")]
            ]
        )
        await callback.message.answer(
            f"❌ <b>موجودی کیف پول کافی نیست!</b>\n\n"
            f"💰 موجودی: <code>{wallet:,}</code> تومان\n"
            f"💰 مبلغ نیاز: <code>{price:,}</code> تومان",
            reply_markup=kb,
            parse_mode="HTML"
        )
        return

    try:
        # کم کردن از کیف پول
        query.add_wallet(user_id, -price)

        # دریافت نام کاربری
        telegram_username = callback.from_user.username or ""

        # ساخت اشتراک در پنل
        result = await query.create_test_user_in_panel(user_id, telegram_username)

        if not result:
            query.add_wallet(user_id, price)
            await callback.message.answer("❌ خطا در ساخت اشتراک تست!\nموجودی شما برگشت داده شد.")
            return

        sub_link = result['sub_link']
        panel_username = result['panel_username']

        # ذخیره اشتراک در دیتابیس
        username = callback.from_user.username or ""

        success, sub_name = query.add_user_subscription(
            user_id=user_id,
            username=username,
            panel=1,
            size="50mb",
            sub_link=sub_link,
            config=sub_link,
            price=price,
            expiry_days=7,
            user_type="test",
            panel_username=panel_username
        )

        if not success:
            query.add_wallet(user_id, price)
            await callback.message.answer("❌ خطا در ذخیره اشتراک!\nموجودی شما برگشت داده شد.")
            return

        # ثبت فاکتور
        invoice_id = query.add_invoice(
            user_id=user_id,
            username=username,
            amount=price,
            payment_method="wallet",
            subscription_id=None,
            invoice_type="test_subscription"
        )

        # دریافت ID اشتراک جدید
        conn = query.connect_data_users()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
        row = cursor.fetchone()
        conn.close()
        new_sub_id = row[0] if row else None

        text = (
            f"✅ <b>پرداخت موفق!</b>\n\n"
            f"🎁 <b>اشتراک تست شما فعال شد!</b>\n\n"
            f"📛 <b>نام اشتراک:</b> {sub_name}\n"
            f"📦 <b>حجم:</b> 50 مگابایت\n"
            f"📅 <b>اعتبار:</b> 7 روز\n"
            f"💰 <b>مبلغ پرداختی:</b> {price:,} تومان\n"
            f"🧾 <b>کد فاکتور:</b> {invoice_id}\n\n"
            f"🔗 <b>لینک اشتراک:</b>\n"
            f"<code>{sub_link}</code>"
        )

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}")]
            ]
        )

        await callback.message.delete()
        await callback.message.answer(text, reply_markup=kb, parse_mode="HTML")

    except Exception as e:
        print(f"pay_test_subscription error: {e}")
        try:
            query.add_wallet(user_id, price)
        except:
            pass
        await callback.message.answer("❌ خطای سیستمی رخ داد.\nدر صورت کسر موجودی، مبلغ به کیف پول شما برگشت داده شد.")

# ===========================================================================================================================
# ================================================  اشتراک های من  =========================================================
# ===========================================================================================================================



# ==================================================================
# اشتراک های من - دریافت اطلاعات مستقیم از پنل با panel_username
# ==================================================================

async def get_subscription_info_from_panel(panel_username: str):
    """دریافت اطلاعات اشتراک از پنل با نام کاربری"""
    if not PANEL_TOKEN:
        return None
    
    headers = {
        "Authorization": f"Bearer {PANEL_TOKEN}",
        "Content-Type": "application/json"
    }
    
    info = {
        'config_links': [],
        'subscription_id': None,
        'status': 'unknown',
        'status_text': 'نامشخص',
        'total_data': 'نامشخص',
        'used_data': 'نامشخص',
        'remaining_data': 'نامشخص',
        'expiry_date': 'نامشخص',
        'sub_link': None
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            # دریافت اطلاعات کاربر
            async with session.get(
                f"https://www.speedur.org:2096/api/user/{panel_username}",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    import json
                    text = await response.text()
                    user_info = json.loads(text)
                    
                    info['subscription_id'] = user_info.get('id')
                    info['status'] = user_info.get('status', 'unknown')
                    info['status_text'] = 'فعال' if user_info.get('status') == 'active' else 'غیرفعال'
                    
                    data_limit = user_info.get('data_limit', 0)
                    if data_limit > 0:
                        gb = data_limit / (1024 * 1024 * 1024)
                        info['total_data'] = f"{gb:.2f} GB"
                    
                    expire = user_info.get('expire')
                    if expire and expire > 0:
                        from datetime import datetime
                        import jdatetime
                        expire_date = datetime.fromtimestamp(expire)
                        jalali_expire = jdatetime.datetime.fromgregorian(datetime=expire_date)
                        info['expiry_date'] = jalali_expire.strftime('%Y-%m-%d')
                    
                    # دریافت لینک ساب (اختیاری)
                    info['sub_link'] = user_info.get('subscription_url', '')
                    
                elif response.status == 404:
                    print(f"⚠️ کاربر {panel_username} در پنل یافت نشد!")
                    return None
                else:
                    return None
            
            # دریافت آمار مصرف
            async with session.get(
                f"https://www.speedur.org:2096/api/user/{panel_username}/usage",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    import json
                    text = await response.text()
                    usage = json.loads(text)
                    
                    used = user_info.get('used_traffic', 0)
                    if used > 0:
                        gb = used / (1024 * 1024 * 1024)
                        info['used_data'] = f"{gb:.2f} GB"
                    
                    # محاسبه باقی‌مانده
                    total = user_info.get('data_limit', 0)
                    if total > 0:
                        remaining = total - used
                        if remaining > 0:
                            remaining_gb = remaining / (1024 * 1024 * 1024)
                            info['remaining_data'] = f"{remaining_gb:.2f} GB"
                        else:
                            info['remaining_data'] = "0 GB"
            
            # دریافت لینک کانفیگ vless
            async with session.get(
                f"https://www.speedur.org:2096/sub/{panel_username}/vless",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    text = await response.text()
                    info['config_links'].append(text.strip())
            
            return info
            
    except Exception as e:
        print(f"❌ خطا در get_subscription_info_from_panel: {e}")
        return None


async def show_subs_page(target_msg, user_id, is_edit=False):
    """نمایش صفحه جاری اشتراک‌ها"""
    data = user_subs_state.get(user_id)
    if not data:
        return
    
    subscriptions = data["subscriptions"]
    page = data["page"]
    per_page = data["per_page"]
    
    total = len(subscriptions)
    start = page * per_page
    end = min(start + per_page, total)
    page_items = subscriptions[start:end]
    
    total_pages = (total + per_page - 1) // per_page
    text = (
        f"📦 **اشتراک های فعال من** (صفحه {page + 1} از {total_pages})\n\n"
        f"لیست سرویس‌های شما آماده است.\n"
        f"برای دیدن جزئیات، روی سرویس موردنظر بزنید."
    )
    
    # دکمه‌های مدیریت برای هر اشتراک
    action_buttons = []
    for sub in page_items:
        action_buttons.append([
            InlineKeyboardButton(
                text=f"📋 {sub.get('name', 'سرویس')}",
                callback_data=f"manage_sub_{sub['id']}"
            )
        ])
    
    # دکمه‌های صفحه‌بندی
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="قبلی", callback_data=f"subs_page_{user_id}_{page - 1}"))
    if end < total:
        nav_buttons.append(InlineKeyboardButton(text="بعدی", callback_data=f"subs_page_{user_id}_{page + 1}"))
    
    if nav_buttons:
        action_buttons.append(nav_buttons)
    
    kb = InlineKeyboardMarkup(inline_keyboard=action_buttons)
    
    if is_edit and hasattr(target_msg, 'edit_text'):
        await target_msg.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        msg = await target_msg.answer(text, reply_markup=kb, parse_mode="HTML")
        user_subs_state[user_id]["message_id"] = msg.message_id


@dp.message(F.text == "اشتراک های من")
@require_join
async def my_subscriptions(message: Message):
    user_id = message.from_user.id
    
    # دریافت اشتراک‌های فعال از دیتابیس (فقط اطلاعات پایه)
    subscriptions = query.get_active_user_subscriptions(user_id)
    
    if not subscriptions:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="خرید اشتراک",icon_custom_emoji_id="5345976085735558094",style="primary", callback_data="bay_sub")]
            ]
        )
        await message.answer(p(
            "{p_emoji53} شما هیچ اشتراک فعالی ندارید.\n\n"
            "برای خرید اشتراک جدید از دکمه زیر استفاده کنید:"),
            reply_markup=kb,
            parse_mode="HTML"
        )
        return
    
    # ذخیره اشتراک‌ها در state
    user_subs_state[user_id] = {
        "subscriptions": subscriptions,
        "page": 0,
        "per_page": 10
    }
    
    await show_subs_page(message, user_id)


@dp.callback_query(F.data.startswith("subs_page_"))
async def subs_page_callback(callback: CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[2])
    page = int(parts[3])
    
    if callback.from_user.id != user_id:
        return await callback.answer("❌ این صفحه متعلق به شما نیست!", show_alert=True)
    
    if user_id in user_subs_state:
        user_subs_state[user_id]["page"] = page
        await show_subs_page(callback.message, user_id, is_edit=True)
    
    await callback.answer()


@dp.callback_query(F.data.startswith("manage_sub_"))
async def manage_subscription(callback: CallbackQuery):
    # ✅ اول خط: پاسخ فوری به تلگرام
    await callback.answer()
    
    try:
        sub_id = int(callback.data.split("_")[2])
    except (IndexError, ValueError):
        return await callback.message.answer("❌ خطا در شناسایی اشتراک!")
    
    user_id = callback.from_user.id
    original_message = callback.message
    
    # دریافت اطلاعات اشتراک از دیتابیس محلی
    data = user_subs_state.get(user_id)
    if not data:
        subscriptions = query.get_active_user_subscriptions(user_id)
        if not subscriptions:
            return await original_message.answer("❌ شما هیچ اشتراک فعالی ندارید!")
        user_subs_state[user_id] = {
            "subscriptions": subscriptions,
            "page": 0,
            "per_page": 10
        }
        data = user_subs_state[user_id]
    
    selected_sub = None
    for sub in data["subscriptions"]:
        if sub["id"] == sub_id:
            selected_sub = sub
            break
    
    if not selected_sub:
        return await original_message.answer("❌ اشتراک یافت نشد!")
    
    # دریافت نام کاربری پنل
    panel_username = selected_sub.get('panel_username') or selected_sub.get('panelusername')
    
    # متغیرهای پیش‌فرض
    sub_link = selected_sub.get('sub_link', '')
    sub_info = None
    
    # اگر panel_username داریم، از پنل اطلاعات بگیر
    if panel_username:
        sub_info = await query.get_user_subscription_info(panel_username)

    
    
    # اگر panel_username نداریم و sub_link داریم، پیام قدیمی بده
    if not panel_username and sub_link:
        await original_message.answer(
            "⚠️ این اشتراک با روش قدیمی خریداری شده است.\n"
            "لطفاً برای مدیریت از طریق لینک ساب اقدام کنید:\n\n"
            f"<code>{sub_link}</code>\n\n"
            "برای اشتراک‌های جدید، این مشکل رفع خواهد شد.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت به لیست", callback_data=f"back_to_subs_list_{user_id}")]
                ]
            )
        )
        try:
            await original_message.delete()
        except:
            pass
        return
    
    if not panel_username and not sub_link:
        await original_message.answer(
            "❌ اطلاعات این اشتراک ناقص است!\n"
            "لطفاً با پشتیبانی تماس بگیرید.",
            parse_mode="HTML"
        )
        return
    
    # ذخیره اطلاعات دریافتی در selected_sub
    # در تابع manage_subscription، بعد از دریافت sub_info از پنل:

    if sub_info:
        # ✅ این مقادیر رو از پنل بگیر (نه از دیتابیس)
        selected_sub['subscription_id'] = sub_info.get('subscription_id', 'نامشخص')
        selected_sub['status'] = sub_info.get('status', 'active')
        selected_sub['status_text'] = sub_info.get('status_text', 'فعال')
        selected_sub['total_data'] = sub_info.get('total_data', 'نامشخص')
        selected_sub['used_data'] = sub_info.get('used_data', 'نامشخص')
        selected_sub['remaining_data'] = sub_info.get('remaining_data', 'نامشخص')

        # ✅ تاریخ انقضا از پنل (اگه None بود، "نامحدود" نشون بده)
        expiry_from_panel = sub_info.get('expiry_date', 'نامحدود')
        if expiry_from_panel and expiry_from_panel != 'نامشخص':
            selected_sub['expiry_date'] = expiry_from_panel
        else:
            selected_sub['expiry_date'] = 'نامحدود'

        # ✅ لینک ساب از پنل
        if sub_info.get('sub_link'):
            selected_sub['sub_link'] = sub_info.get('sub_link')

        # ✅ کانفیگ لینک‌ها
        if sub_info.get('config_links'):
            selected_sub['config_links'] = sub_info.get('config_links')
        
    user_subs_state[user_id]["selected_sub"] = selected_sub
    
    name = selected_sub.get('name', 'سرویس')
    
    # دریافت تاریخ‌ها از دیتابیس محلی
    purchase_date = selected_sub.get('purchase_date', 'نامشخص')
    expiry_date = selected_sub.get('expiry_date', 'نامحدود')

    purchase_date_display = reverse_date(purchase_date)

    if expiry_date in ["نامحدود", None, ""]:
        expiry_date_display = "نامحدود"
    else:
        expiry_date_display = reverse_date(expiry_date)
    
    # وضعیت با ایموجی
    status_emoji = "✅" if selected_sub.get('status') == 'active' else "❌"
    
    # ساخت متن پیام
    text = (
        f"📦 <b>اطلاعات و مدیریت اشتراک شما:</b>\n\n"
        f"{{p_emoji58}} نام سرویس: <b>{name}</b>\n"
        f"🆔 نام در پنل: <code>{panel_username}</code>\n"
        f"{{p_emoji59}} شناسه سرویس: <code>{selected_sub.get('subscription_id', 'نامشخص')}</code>\n"
        f"📅 تاریخ خرید: {purchase_date_display}\n"
        f"⏰ تاریخ پایان: {expiry_date_display}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"┣ {status_emoji} وضعیت: {selected_sub.get('status_text', 'نامشخص')}\n"
        f"┣ 📦 حجم کل: {selected_sub.get('total_data', 'نامشخص')}\n"
        f"┣ 📤 مصرف شده: {selected_sub.get('used_data', 'نامشخص')}\n"
        f"┗ 📥 باقی‌مانده: {selected_sub.get('remaining_data', 'نامشخص')}\n\n\n"
        f"🔗 لینک ساب:\n<code>{selected_sub['sub_link']}</code>\n\n\n"
        f"برای اتصال لطفا روی دکمه کپی کانفیگ کلیک کنید بعد وارد برنامتون کنید.\n"
        f"اگر مشکلی بود از منوی پشتیبانی به پیوی بنده مراجعه کنید."
    )
    
    # دکمه‌ها
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="باز کردن لینک ساب", url=sub_link)],  # ✅ هر دکمه داخل [ ]
            [InlineKeyboardButton(text="مشاهده همه کانفیگ ها", callback_data=f"get_sub_config_{sub_id}")],
            [InlineKeyboardButton(text="تغییر نام", callback_data=f"rename_sub_{sub_id}", icon_custom_emoji_id="5348224471050238603"),
             InlineKeyboardButton(text="تمدید سرویس", callback_data="none")],
            [InlineKeyboardButton(text="بروزرسانی",icon_custom_emoji_id="5346231249742612723", style="primary",callback_data=f"refresh_manage_{sub_id}")],
            [InlineKeyboardButton(text="بازگشت به لیست", icon_custom_emoji_id="5348027727188344540", style="danger",callback_data=f"back_to_subs_list_{user_id}")]
    ]
)
    
    # حذف پیام قبلی و ارسال جدید
    try:
        await original_message.delete()
    except:
        pass
    
    await original_message.answer(p(text), reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data.startswith("refresh_manage_"))
async def refresh_manage(callback: CallbackQuery):
    sub_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    await callback.answer("🔄 در حال بروزرسانی...")
    
    data = user_subs_state.get(user_id)
    if not data:
        return await callback.message.answer("❌ خطا!")
    
    selected_sub = None
    for sub in data["subscriptions"]:
        if sub["id"] == sub_id:
            selected_sub = sub
            break
    
    if not selected_sub:
        return await callback.message.answer("❌ اشتراک یافت نشد!")
    
    panel_username = selected_sub.get('panel_username')
    
    if not panel_username:
        await callback.message.answer("❌ اطلاعات این اشتراک ناقص است!", parse_mode="HTML")
        return
    
    # دریافت اطلاعات جدید از پنل
    sub_info = await get_subscription_info_from_panel(panel_username)

    if sub_info is None:
        await callback.answer()

        try:
            await callback.message.answer(
                "⚠️ اتصال به پنل برقرار نشد یا اشتراک در پنل پیدا نشد.\n"
                "اطلاعات ذخیره شده در ربات تغییری نکرد."
            )
        except:
            pass

        return
    
    # به‌روزرسانی اطلاعات
    selected_sub['subscription_id'] = sub_info.get('subscription_id', 'نامشخص')
    selected_sub['status'] = sub_info.get('status', 'active')
    selected_sub['status_text'] = sub_info.get('status_text', 'فعال')
    selected_sub['total_data'] = sub_info.get('total_data', 'نامشخص')
    selected_sub['used_data'] = sub_info.get('used_data', 'نامشخص')
    selected_sub['remaining_data'] = sub_info.get('remaining_data', 'نامشخص')
    selected_sub['sub_link'] = sub_info.get('sub_link', '')
    selected_sub['config_links'] = sub_info.get('config_links', [])
    
    user_subs_state[user_id]["selected_sub"] = selected_sub
    
    name = selected_sub.get('name', 'سرویس')
    sub_link = selected_sub.get('sub_link', '')
    purchase_date = selected_sub.get('purchase_date', 'نامشخص')
    expiry_date = selected_sub.get('expiry_date', 'نامشخص')
    
    purchase_date_display = reverse_date(purchase_date)
    expiry_date_display = reverse_date(expiry_date)
    status_emoji = "✅" if selected_sub.get('status') == 'active' else "❌"
    
    text = (
        f"📦 <b>اطلاعات و مدیریت اشتراک شما:</b>\n\n"
        f"{{p_emoji58}} نام سرویس: <b>{name}</b>\n"
        f"🆔 نام در پنل: <code>{panel_username}</code>\n"
        f"{{p_emoji59}} شناسه سرویس: <code>{selected_sub.get('subscription_id', 'نامشخص')}</code>\n"
        f"📅 تاریخ خرید: {purchase_date_display}\n"
        f"⏰ تاریخ پایان: {expiry_date_display}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"┣ {status_emoji} وضعیت: {selected_sub.get('status_text', 'نامشخص')}\n"
        f"┣ 📦 حجم کل: {selected_sub.get('total_data', 'نامشخص')}\n"
        f"┣ 📤 مصرف شده: {selected_sub.get('used_data', 'نامشخص')}\n"
        f"┗ 📥 باقی‌مانده: {selected_sub.get('remaining_data', 'نامشخص')}\n\n\n"
        f"🔗 لینک ساب:\n<code>{selected_sub['sub_link']}</code>\n\n\n"
        f"برای اتصال لطفا روی دکمه کپی کانفیگ کلیک کنید بعد وارد برنامتون کنید.\n"
        f"اگر مشکلی بود از منوی پشتیبانی به پیوی بنده مراجعه کنید."
    )
    
    # دکمه‌ها
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="باز کردن لینک ساب", url=sub_link)],  # ✅ هر دکمه داخل [ ]
            [InlineKeyboardButton(text="مشاهده همه کانفیگ ها", callback_data=f"get_sub_config_{sub_id}")],
            [InlineKeyboardButton(text="تغییر نام", callback_data=f"rename_sub_{sub_id}", icon_custom_emoji_id="5348224471050238603"),
             InlineKeyboardButton(text="تمدید سرویس", callback_data="none")],
            [InlineKeyboardButton(text="بروزرسانی",icon_custom_emoji_id="5346231249742612723", style="primary",callback_data=f"refresh_manage_{sub_id}")],
            [InlineKeyboardButton(text="بازگشت به لیست", icon_custom_emoji_id="5348027727188344540", style="danger",callback_data=f"back_to_subs_list_{user_id}")]
    ]
)
    
    try:
        await callback.message.edit_text(p(text), reply_markup=kb, parse_mode="HTML")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("ℹ️ اطلاعات از قبل به‌روز بود", show_alert=False)
        else:
            await callback.message.edit_text(p(text), reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data.startswith("get_sub_config_"))
async def get_sub_config(callback: CallbackQuery):
    sub_id = int(callback.data.split("_")[3])
    user_id = callback.from_user.id
    
    await callback.answer("📋 در حال دریافت کانفیگ از پنل...")
    
    data = user_subs_state.get(user_id)
    if not data:
        return await callback.message.answer("❌ خطا!")
    
    selected_sub = None
    for sub in data["subscriptions"]:
        if sub["id"] == sub_id:
            selected_sub = sub
            break
    
    if not selected_sub:
        return await callback.message.answer("❌ اشتراک یافت نشد!")
    
    panel_username = selected_sub.get('panel_username') or selected_sub.get('panelusername')
    
    if not panel_username:
        # اگر panel_username نداریم، فقط لینک ساب رو نشون بده
        sub_link = selected_sub.get('sub_link', '')
        await callback.message.edit_text(
            f"📋 <b>لینک اشتراک (ساب)</b>\n\n"
            f"<code>{sub_link}</code>\n\n"
            f"✅ روی متن ضربه بزنید و کپی کنید.\n"
            f"⚠️ این لینک فقط برای نرم‌افزارهای کلاینت قابل استفاده است.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت به مدیریت", callback_data=f"manage_sub_{sub_id}")]
                ]
            )
        )
        return
    
    # دریافت کانفیگ واقعی از پنل
    try:
        headers = {
            "Authorization": f"Bearer {PANEL_TOKEN}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            # تلاش برای دریافت کانفیگ با فرمت‌های مختلف
            config_text = None
            
            # روش 1: links
            async with session.get(
                f"{PANEL_URL}/sub/{panel_username}/links",
                headers=headers,
                ssl=False
            ) as response:

                if response.status == 200:

                    config_text = await response.text()

                    print("========== RAW RESPONSE ==========")
                    print(config_text[:500])
                    print("==================================")

                    try:
                        import base64

                        decoded = base64.b64decode(
                            config_text
                        ).decode(
                            "utf-8",
                            errors="ignore"
                        )

                        if (
                            "vless://" in decoded
                            or "vmess://" in decoded
                            or "trojan://" in decoded
                        ):
                            config_text = decoded
                            print("✅ Base64 decode شد")

                    except Exception as e:
                        print(f"❌ Decode Error: {e}")

                        ("✅ کانفیگ از /links دریافت شد")
            
            # روش 2: xray
            if not config_text:
                async with session.get(
                    f"{PANEL_URL}/sub/{panel_username}/xray",
                    headers=headers,
                    ssl=False
                ) as response:
                    if response.status == 200:
                        config_text = await response.text()
                        print(f"✅ کانفیگ از /xray دریافت شد")
                        print("STATUS:", response.status)
                        print("FIRST 200:")
                        print(config_text[:200])
            
            # روش 3: clash
            if not config_text:
                async with session.get(
                    f"{PANEL_URL}/sub/{panel_username}/clash",
                    headers=headers,
                    ssl=False
                ) as response:
                    if response.status == 200:
                        config_text = await response.text()
                        print(f"✅ کانفیگ از /clash دریافت شد")
            
            # روش 4: sub_link مستقیم (آخرین راه)
            if not config_text:
                sub_link = selected_sub.get('sub_link', '')

                async with session.get(
                    sub_link,
                    headers=headers,
                    ssl=False
                ) as response:

                    if response.status == 200:

                        config_text = await response.text()

                        try:
                            import base64

                            decoded = base64.b64decode(
                                config_text
                            ).decode(
                                "utf-8",
                               errors="ignore"
                            )

                            if "vless://" in decoded:
                                config_text = decoded
                                print("✅ کانفیگ sub_link decode شد")

                        except Exception as e:
                            print("❌ خطای decode:", e)

                        print("✅ کانفیگ از sub_link دریافت شد")
            
            if config_text:
                # محدودیت طول پیام
                if len(config_text) > 4000:
                    config_text = config_text[:3997] + "..."
                
                await callback.message.edit_text(
                    f"📋 <b>کانفیگ اشتراک {selected_sub.get('name', 'شما')}</b>\n\n"
                    f"<code>{config_text}</code>\n\n"
                    f"✅ روی متن ضربه بزنید و کپی کنید.\n"
                    f"📌 این کانفیگ رو داخل نرم‌افزار V2RayNG، Nekobox یا مشابه وارد کنید.",
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔙 بازگشت به مدیریت", callback_data=f"manage_sub_{sub_id}")]
                        ]
                    )
                )
            else:
                # اگر هیچ کانفیگی دریافت نشد، لینک ساب رو نشون بده
                sub_link = selected_sub.get('sub_link', '')
                await callback.message.edit_text(
                    f"📋 <b>لینک اشتراک (ساب)</b>\n\n"
                    f"<code>{sub_link}</code>\n\n"
                    f"✅ روی متن ضربه بزنید و کپی کنید.\n"
                    f"⚠️ کانفیگ vless دریافت نشد، از لینک ساب استفاده کنید.",
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text="🔙 بازگشت به مدیریت", callback_data=f"manage_sub_{sub_id}")]
                        ]
                    )
                )
                
    except Exception as e:
        print(f"❌ خطا در دریافت کانفیگ: {e}")
        sub_link = selected_sub.get('sub_link', '')
        await callback.message.edit_text(
            f"❌ **خطا در دریافت کانفیگ!**\n\n"
            f"لطفاً از لینک ساب زیر استفاده کنید:\n\n"
            f"<code>{sub_link}</code>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت به مدیریت", callback_data=f"manage_sub_{sub_id}")]
                ]
            )
        )



@dp.callback_query(F.data.startswith("rename_sub_"))
async def rename_subscription(callback: CallbackQuery):
    sub_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    waiting_for_rename[user_id] = sub_id
    
    await callback.message.edit_text(
        f"✏️ **تغییر نام اشتراک**\n\n"
        f"لطفاً نام جدید مورد نظر خود را وارد کنید:\n\n"
        f"⚠️ نام باید بین 3 تا 30 کاراکتر باشد.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔙 انصراف", callback_data=f"manage_sub_{sub_id}")]
            ]
        ),
        parse_mode="HTML"
    )
    await callback.answer()


@dp.message(lambda m: waiting_for_rename.get(m.from_user.id))
async def handle_rename_input(message: Message):
    user_id = message.from_user.id
    sub_id = waiting_for_rename.pop(user_id)
    
    new_name = message.text.strip()
    
    if len(new_name) < 3 or len(new_name) > 30:
        await message.answer("❌ نام باید بین 3 تا 30 کاراکتر باشد!")
        return
    
    success, msg = query.rename_subscription(sub_id, new_name)
    
    if success:
        await message.answer(f"✅ {msg} به `{new_name}`", parse_mode="Markdown")
        
        if user_id in user_subs_state:
            subscriptions = query.get_active_user_subscriptions(user_id)
            user_subs_state[user_id]["subscriptions"] = subscriptions
    else:
        await message.answer(f"❌ {msg}")
    
    try:
        await message.delete()
    except:
        pass
    
    await show_subs_page(message, user_id)


@dp.callback_query(F.data.startswith("back_to_subs_list_"))
async def back_to_subs_list(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[4])
    
    if callback.from_user.id != user_id:
        return await callback.answer("❌ این صفحه متعلق به شما نیست!", show_alert=True)
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await show_subs_page(callback.message, user_id)
    await callback.answer()


# ================================================================================================================

# ===========================================================================================================================

@dp.callback_query(F.data == "back_to_main_from_subs")
async def back_to_main_from_subs(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    user_subs_state.pop(user_id, None)
    waiting_for_rename.pop(user_id, None)
    
    kb = get_main_keyboard(user_id)
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(
        "به منوی اصلی بازگشتید.",
        reply_markup=kb
    )
    await callback.answer()
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
def reverse_date(date_str):
    """تبدیل تاریخ از فرمت سال-ماه-روز به روز-ماه-سال با صفر جلویی"""
    if not date_str or date_str == "نامشخص":
        return "نامشخص"
    
    # حذف ساعت اگر وجود داشت
    if ' ' in date_str:
        date_str = date_str.split(' ')[0]
    
    # تبدیل فرمت
    if '-' in date_str:
        parts = date_str.split('-')
        if len(parts) == 3:
            # اگر فرمت سال-ماه-روز است (میلادی یا شمسی با سال اول)
            if len(parts[0]) == 4 and parts[0].isdigit():
                # سال-ماه-روز -> روز-ماه-سال
                return f"{int(parts[2]):02d}-{int(parts[1]):02d}-{parts[0]}"
            else:
                # اگر فرمت روز-ماه-سال است، فقط صفر جلویی اضافه کن
                day = int(parts[0])
                month = int(parts[1])
                year = parts[2]
                return f"{day:02d}-{month:02d}-{year}"
    return date_str

# ===========================================================================================================================
# ================================================  پروفایل  ===============================================================
# ===========================================================================================================================

##### message Handle profaile
@dp.message(F.text == "پروفایل")
@require_join
async def profile(message: Message):
    ikb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزایش موجودی", icon_custom_emoji_id="5397916757333654639", style="success", callback_data="profile_wallet_charge")],
        ]
    )
    
    user_id = message.from_user.id
    wallet_amount = query.get_wallet(user_id)
    
    # ✅ دریافت آمار واقعی
    subscriptions_count = query.get_user_subscriptions_count(user_id)
    invoices_count = query.get_user_invoices_count(user_id)
    
    # دریافت تاریخ عضویت
    join_date_raw = query.get_user_join_date(user_id)
    
    if join_date_raw and join_date_raw != "نامشخص":
        if ' ' in join_date_raw:
            join_date_raw = join_date_raw.split(' ')[0]
        join_date_str = reverse_date(join_date_raw)
    else:
        from datetime import datetime
        import jdatetime
        now = datetime.now()
        jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
        join_date_str = f"{jalali_now.day}-{jalali_now.month}-{jalali_now.year}"
    
    user_type = "👑 ادمین" if query.is_admin(user_id) else ("⭐ VIP" if query.is_vip(user_id) else "👤 معمولی")
    
    text = p(
        "{p_emoji17} <b>داشبورد حساب کاربری</b>\n\n\n"
        "{p_emoji40} <b>نام:</b> {}\n"
        "{p_emoji41} <b>آیدی عددی:</b> <code>{}</code>\n"
        "{p_emoji42} <b>موجودی:</b> <code>{:,}</code> تومان\n\n"
        "{p_emoji43} تعداد سرویس های خریداری شده: {} عدد\n"
        "{p_emoji44} تعداد فاکتور های پرداخت شده: {} عدد\n"
        "{p_emoji46} <b>نوع کاربری:</b> {}\n\n"
        "{p_emoji47} <b>عضویت:</b> <code>{}</code>\n\n\n"
        "برای افزایش موجودی کیف پول خود، لطفاً روی دکمه <b>({p_emoji48} افزایش موجودی)</b> کلیک کنید."
    ).format(
        message.from_user.first_name,
        user_id,
        wallet_amount,
        subscriptions_count,  # ✅ تعداد سرویس‌ها
        invoices_count,       # ✅ تعداد فاکتورها
        user_type,
        join_date_str
    )
    
    await message.answer(text, reply_markup=ikb, parse_mode="HTML")

@dp.callback_query(F.data == "profile")
async def profaile(callback: CallbackQuery):
    ikb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزایش موجودی", icon_custom_emoji_id="5397916757333654639", style="success", callback_data="profile_wallet_charge")],
        ]
    )
    
    user_id = callback.from_user.id  # ✅ این درست‌تر است
    wallet_amount = query.get_wallet(user_id)
    
    # دریافت تاریخ عضویت
    join_date_raw = query.get_user_join_date(user_id)
    
    if join_date_raw and join_date_raw != "نامشخص":
        if ' ' in join_date_raw:
            join_date_raw = join_date_raw.split(' ')[0]
        
        if '-' in join_date_raw:
            parts = join_date_raw.split('-')
            if len(parts) == 3:
                if len(parts[0]) == 4 and parts[0].isdigit():
                    day = int(parts[2])
                    month = int(parts[1])
                    year = parts[0]
                    join_date_str = f"{day:02d}-{month:02d}-{year}"
                else:
                    day = int(parts[0])
                    month = int(parts[1])
                    year = parts[2]
                    join_date_str = f"{day:02d}-{month:02d}-{year}"
            else:
                join_date_str = join_date_raw
        else:
            join_date_str = join_date_raw
    else:
        from datetime import datetime
        import jdatetime
        now = datetime.now()
        jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
        join_date_str = f"{jalali_now.day:02d}-{jalali_now.month:02d}-{jalali_now.year}"
    
    # بررسی نوع کاربری - با print برای دیباگ
    is_admin_user = query.is_admin(user_id)
    is_vip_user = query.is_vip(user_id)
    
    print(f"user_id: {user_id}, is_admin: {is_admin_user}, is_vip: {is_vip_user}")  # برای دیباگ
    
    if is_admin_user:
        user_type = "👑 ادمین"
    elif is_vip_user:
        user_type = "⭐ VIP"
    else:
        user_type = "👤 معمولی"
    
    text = p(
        "{p_emoji17} <b>داشبورد حساب کاربری</b>\n\n\n"
        "{p_emoji40} <b>نام:</b> {}\n"
        "{p_emoji41} <b>آیدی عددی:</b> <code>{}</code>\n"
        "{p_emoji42} <b>موجودی:</b> <code>{:,}</code> تومان\n\n"
        "{p_emoji43} تعداد سرویس های خریداری شده: {} عدد\n"
        "{p_emoji44} تعداد فاکتور های پرداخت شده: {} عدد\n"
        "{p_emoji46} <b>نوع کاربری:</b> {}\n\n"
        "{p_emoji47} <b>عضویت:</b> <code>{}</code>\n\n\n"
        "برای افزایش موجودی کیف پول خود، لطفاً روی دکمه <b>({p_emoji48} افزایش موجودی)</b> کلیک کنید."
    ).format(
        callback.message.from_user.first_name,
        user_id,
        wallet_amount,
        user_type,
        join_date_str
    )
    
    await callback.message.edit_text(text, reply_markup=ikb, parse_mode="HTML")



###### message Handle Support
@dp.message(F.text == "پشتیبانی")

async def support_handler(message: Message):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="پیوی پشتیبانی",url="https://t.me/tS_MMD10",  icon_custom_emoji_id="5443038326535759644", style="primary",),
            InlineKeyboardButton(text="سوالات رایج",callback_data="faq_support",  icon_custom_emoji_id="5314504236132747481", style="danger")]]
)

    await message.answer(
        p("به بخش پشتیبانی خوش اومدید .\n\n"
        "اگر جواب سوالتان را داخل بخش \n(سوالات رایج{p_emoji1}) پیدا نکردید، پیوی پشتیبانی {p_emoji6} پیام بدید."),
        reply_markup=kb,
        parse_mode="HTML"
        )
    
# ===========================================================================================================================
# ===================================================  پنل همکاری  =========================================================
# ===========================================================================================================================
@dp.message(F.text == "پنل همکاری")
@require_join
async def partner_panel(message: Message):
    user_id = message.from_user.id
    
    # اگر کاربر قبلاً همکار است
    if query.is_partner(user_id):
        await message.answer(
            p(f"<b>شما در حال حاضر عضو پنل همکاری هستید! {{p_emoji21}}</b>"),
            reply_markup=get_main_keyboard(user_id),
            parse_mode="HTML"  
        )
        return
    
    # شروع فرآیند درخواست
    waiting_for_partner_request[user_id] = 0  # مرحله 0: شروع
    partner_answers[user_id] = []
    
    # حذف کیبورد موقتاً
    temp_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="انصراف از درخواست",icon_custom_emoji_id="5348027727188344540",style="danger")]],
        resize_keyboard=True
    )
    
    text = (
        f"{{p_emoji50}} <b>فرم درخواست همکاری</b>\n\n"
        f"برای عضویت در پنل همکاری، لطفاً به سوالات زیر پاسخ دهید:\n\n"
        f"{PARTNER_QUESTIONS[0]}\n\n"
        f"{{p_emoji49}} <b>توجه:</b> با ورود به پنل همکاری، نمیتوانید \n( پایین 300,000 ) شارژ یا خرید کنید.\n"
        f"در صورتی که شرایط خرید رو داشتید درخواست بدید"
    )

    await message.answer(p(text),
        reply_markup=temp_kb,
        parse_mode="HTML"
    )


@dp.message(lambda m: m.from_user.id in waiting_for_partner_request)
async def handle_partner_answers(message: Message):
    user_id = message.from_user.id
    
    # انصراف از درخواست
    if message.text == "انصراف از درخواست":
        waiting_for_partner_request.pop(user_id, None)
        partner_answers.pop(user_id, None)
        await message.answer(
            "❌ درخواست همکاری لغو شد.",
            reply_markup=get_main_keyboard(user_id)
        )
        return
    
    step = waiting_for_partner_request[user_id]
    answers = partner_answers.get(user_id, [])
    
    # ذخیره پاسخ
    answers.append(message.text)
    partner_answers[user_id] = answers
    
    # مرحله بعد
    if step < len(PARTNER_QUESTIONS) - 1:
        waiting_for_partner_request[user_id] = step + 1
    
        text = (
        f"{PARTNER_QUESTIONS[step + 1]}\n\n"
        f"({step + 2} از {len(PARTNER_QUESTIONS)})"
        )
    
        await message.answer(
            p(text),  # ✅ درست: p() روی متن اعمال می‌شود
            parse_mode="HTML"
    )
    else:
        # تمام سوالات جواب داده شد
        waiting_for_partner_request.pop(user_id, None)
        
        # ذخیره درخواست در دیتابیس
        username = message.from_user.username or f"user_{user_id}"
        query.add_partner_request(user_id, username, answers)
        
        # ارسال به کانال پرداخت‌ها برای ادمین
        CHANNEL_PAY = int(os.getenv("ID_CHANNEL_PAY", "-1001234567890"))
        
        answers_text = ""
        for i, (q, a) in enumerate(zip(PARTNER_QUESTIONS, answers), 1):
            answers_text += f"\nسوال {p(q)}\n<b>پاسخ:</b> {a}\n\n"
        
        admin_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ تایید عضویت", callback_data=f"approve_partner_{user_id}", style="success"),
                    InlineKeyboardButton(text="❌ رد درخواست", callback_data=f"reject_partner_{user_id}", style="danger")
                ]
            ]
        )
        
        caption = p(
            f"{{p_emoji45}} <b>درخواست عضویت همکار جدید</b>\n\n"
            f"👤 ایدی عددی کاربر: <code>{user_id}</code>\n"
            f"📝 نام کاربری: @{username}\n"
            f"📅 تاریخ درخواست: {query.get_tehran_jalali()}\n\n"
            f"📋 <b>پاسخ‌ها:</b>\n{answers_text}\n"
            f"لطفاً درخواست را بررسی کنید."
        )
        
        try:
            await bot.send_message(
                chat_id=CHANNEL_PAY,
                text=p(caption),
                reply_markup=admin_kb,
                parse_mode="HTML"
            )
            
            await message.answer(
                f"✅ <b>درخواست همکاری شما با موفقیت ارسال شد!</b>\n\n"
                f"🕐 پس از تایید ادمین، عضویت شما فعال می‌شود.\n"
                f"🔔 لطفاً صبور باشید، در اسرع وقت بررسی می‌شود.",
                reply_markup=get_main_keyboard(user_id),
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"❌ خطا در ارسال درخواست همکاری: {e}")
            await message.answer(
                f"❌ <b>خطا در ارسال درخواست!</b>\n\n"
                f"لطفاً بعداً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید.",
                reply_markup=get_main_keyboard(user_id),
                parse_mode="HTML"
            )

@dp.callback_query(F.data.startswith("approve_partner_"))
async def approve_partner_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[2])
    
    # تایید درخواست و افزودن به همکاران
    success = query.approve_partner_request(user_id)
    
    if success:
        # اطلاع به کاربر
        try:
            await bot.send_message(
                user_id,
                "✅ <b>تبریک! عضویت شما در پنل همکاری تایید شد!</b>\n\n"
                "اکنون می‌توانید از پنل همکاری استفاده کنید.\n\n"
                "برای استعلام کمیسیون و اطلاعات بیشتر با پشتیبانی تماس بگیرید.",
                parse_mode="HTML"
            )
        except:
            pass
        
        ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ عضویت تایید شد", callback_data="none", style="success", disabled=True)],
            ]
        )
        
        # ویرایش پیام در کانال
        await callback.message.edit_text(
            f"{callback.message.text}\n\n✅ **وضعیت: تایید شد**\n✅ تایید شده توسط: {callback.from_user.full_name}",
            reply_markup=ikb,
            parse_mode="HTML"
        )
        
        await callback.answer("✅ درخواست همکاری تایید شد", show_alert=True)
    else:
        await callback.answer("❌ خطا در تایید درخواست!", show_alert=True)


@dp.callback_query(F.data.startswith("reject_partner_"))
async def reject_partner_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[2])
    
    success = query.reject_partner_request(user_id)
    
    if success:
        # اطلاع به کاربر
        try:
            await bot.send_message(
                user_id,
                f"❌ <b>متاسفانه درخواست همکاری شما رد شد!</b>\n\n"
                f"لطفاً با پشتیبانی تماس بگیرید.",
                parse_mode="HTML"
            )
        except:
            pass
        
        ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="❌ درخواست رد شد", callback_data="none", style="danger", disabled=True)],
            ]
        )
        
        await callback.message.edit_text(
            f"{callback.message.text}\n\n❌ **وضعیت: رد شد**\n❌ رد شده توسط: {callback.from_user.full_name}",
            reply_markup=ikb,
            parse_mode="HTML"
        )
        
        await callback.answer("❌ درخواست همکاری رد شد", show_alert=True)
    else:
        await callback.answer("❌ خطا در رد درخواست!", show_alert=True)


@dp.message(F.text == "انصراف از درخواست")
async def cancel_partner_request(message: Message):
    user_id = message.from_user.id

    waiting_for_partner_request.pop(user_id, None)
    partner_answers.pop(user_id, None)
    await message.answer(
            "❌ درخواست همکاری لغو شد.",
            reply_markup=get_main_keyboard(user_id)
        )
    return
    
# ===========================================================================================================================
# ================================================  اموزش اتصال  =========================================================
# ===========================================================================================================================
@dp.message(F.text == "آموزش اتصال")
async def teach_connection(message: Message):


    await message.answer(p("این بخش به زودی فعال می‌شود! {p_emoji49}"),parse_mode="HTML")

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ================================================  مدیریت  ================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
###### message Handle Management
@dp.message(F.text == "مدیریت")
async def management_handler(message: Message):

    if is_admin(message.from_user.id):

        has_manager_access  = is_manager(message.from_user.id)

        admin_kb = []
        
        # دکمه آمار ربات (برای همه ادمین‌ها)
        admin_kb.append([KeyboardButton(text="آمار ربات", icon_custom_emoji_id="5345901121376371010", style="Primary")])

        admin_kb.append([KeyboardButton(text="تنظیمات", icon_custom_emoji_id="5348292765325212780")])

        # فقط اگر مدیرکل هست، دکمه بخش ادمین‌ها رو نشون بده
        if has_manager_access :
            admin_kb.append([
                KeyboardButton(text="بخش ادمین ها", icon_custom_emoji_id="5346136537123801643")
            ])

        admin_kb.append([
            KeyboardButton(text="مدیریت کاربران", icon_custom_emoji_id="5346267671065281783"),
        ])
        # دکمه‌های دیگر (برای همه ادمین‌ها)
        admin_kb.append([
            KeyboardButton(text="بخش اشتراک ها", icon_custom_emoji_id="5346267671065281783"),
            KeyboardButton(text="بخش قیمت ها", icon_custom_emoji_id="5348392971207194994")
        ])
        admin_kb.append([KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")])
        
        admin_kb_markup = ReplyKeyboardMarkup(
            keyboard=admin_kb,
            resize_keyboard=True
)
        
        await message.answer(
            "ادمین گرامی به پنل مدیریت خوش آمدید، "
            "برای انجام عملیات مورد نظر یکی از دکمه های منو را انتخاب کنید.",
            reply_markup=admin_kb_markup
        )
    else:
        await message.answer(
            "❌ شما دسترسی مدیریت ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ================================
# دکمه آمار ربات
# ================================
@dp.message(F.text == "آمار ربات")
async def bot_statistics(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer(
            "❌ شما به مدیریت دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )
    
    # ارسال پیام لودینگ
    loading_msg = await message.answer("⏳ در حال دریافت آمار ربات... لطفاً صبر کنید...")
    
    # دریافت آمار
    total_users = query.get_total_users()
    today_users = query.get_today_users()
    yesterday_users = query.get_yesterday_users()
    week_users = query.get_week_users()
    month_users = query.get_month_users()
    
    total_invoices = query.get_total_invoices()
    total_services = query.get_total_services()
    sold_services = query.get_sold_services()
    
    # آمار فروش (خرید اشتراک)
    total_sales = query.get_total_sales()
    today_sales = query.get_today_sales()
    yesterday_sales = query.get_yesterday_sales()
    week_sales = query.get_week_sales()
    month_sales = query.get_month_sales()
    
    # ✅ آمار افزایش موجودی (جدگانه)
    total_charges = query.get_total_wallet_charges()
    today_charges = query.get_today_wallet_charges()
    total_charges_count = query.get_total_wallet_charges_count()
    
    # دریافت تاریخ و زمان فعلی
    current_datetime = query.get_current_jalali_datetime()
    
    # ساخت متن آمار
    text = (
        f"📊 <b>آمار ربات شما</b> 🕒 در تاریخ {current_datetime} ، به شرح زیر می‌باشد\n\n"
        f"👥 <b>تعداد کل کاربران:</b> {total_users:,}\n\n"
        f"🗓 <b>آمار عضویت:</b>\n"
        f"┣ 📅 عضویت امروز: {today_users:,}\n"
        f"┣ 📅 عضویت دیروز: {yesterday_users:,}\n"
        f"┣ 🕰 عضویت این هفته: {week_users:,}\n"
        f"┗ 📆 عضویت این ماه: {month_users:,}\n\n"
        f"🗂 <b>تعداد فاکتورهای پرداخت شده:</b> {total_invoices:,}\n\n"
        f"💎 <b>آمار سرویس‌ها:</b>\n"
        f"┣ 📦 سرویس‌های موجود: {total_services:,}\n"
        f"┗ 📦 سرویس‌های فروخته شده: {sold_services:,}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💳 <b>آمار افزایش موجودی (شارژ کیف پول):</b>\n"
        f"┣ 💰 کل شارژ: {total_charges:,} تومان\n"
        f"┣ 📊 تعداد دفعات: {total_charges_count:,} بار\n"
        f"┗ 💶 شارژ امروز: {today_charges:,} تومان\n\n"
        f"💰 <b>آمار فروش:</b>\n"
        f"┣ 💰 فروش کل: {total_sales:,} تومان\n"
        f"┣ 💶 فروش امروز: {today_sales:,} تومان\n"
        f"┣ 💸 فروش دیروز: {yesterday_sales:,} تومان\n"
        f"┣ 💰 فروش این هفته: {week_sales:,} تومان\n"
        f"┗ 💳 فروش این ماه: {month_sales:,} تومان"
    )
    
    # حذف پیام لودینگ و ارسال آمار
    try:
        await loading_msg.delete()
    except:
        pass
    
    # دکمه بروزرسانی
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بروزرسانی آمار", callback_data="refresh_stats", style="primary")],
        ]
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data == "refresh_stats")
async def refresh_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    await callback.answer("🔄 در حال بروزرسانی آمار...")
    
    # دریافت مجدد آمار
    total_users = query.get_total_users()
    today_users = query.get_today_users()
    yesterday_users = query.get_yesterday_users()
    week_users = query.get_week_users()
    month_users = query.get_month_users()
    
    total_invoices = query.get_total_invoices()
    total_services = query.get_total_services()
    sold_services = query.get_sold_services()
    
    # آمار فروش (خرید اشتراک)
    total_sales = query.get_total_sales()
    today_sales = query.get_today_sales()
    yesterday_sales = query.get_yesterday_sales()
    week_sales = query.get_week_sales()
    month_sales = query.get_month_sales()
    
    # ✅ آمار افزایش موجودی (جدگانه)
    total_charges = query.get_total_wallet_charges()
    today_charges = query.get_today_wallet_charges()
    total_charges_count = query.get_total_wallet_charges_count()
    
    current_datetime = query.get_current_jalali_datetime()
    
    text = (
        f"📊 <b>آمار ربات شما</b> 🕒 در تاریخ {current_datetime} ، به شرح زیر می‌باشد\n\n"
        f"👥 <b>تعداد کل کاربران:</b> {total_users:,}\n\n"
        f"🗓 <b>آمار عضویت:</b>\n"
        f"┣ 📅 عضویت امروز: {today_users:,}\n"
        f"┣ 📅 عضویت دیروز: {yesterday_users:,}\n"
        f"┣ 🕰 عضویت این هفته: {week_users:,}\n"
        f"┗ 📆 عضویت این ماه: {month_users:,}\n\n"
        f"🗂 <b>تعداد فاکتورهای پرداخت شده:</b> {total_invoices:,}\n\n"
        f"💎 <b>آمار سرویس‌ها:</b>\n"
        f"┣ 📦 سرویس‌های موجود: {total_services:,}\n"
        f"┗ 📦 سرویس‌های فروخته شده: {sold_services:,}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💳 <b>آمار افزایش موجودی (شارژ کیف پول):</b>\n"
        f"┣ 💰 کل شارژ: {total_charges:,} تومان\n"
        f"┣ 📊 تعداد دفعات: {total_charges_count:,} بار\n"
        f"┗ 💶 شارژ امروز: {today_charges:,} تومان\n\n"
        f"💰 <b>آمار فروش:</b>\n"
        f"┣ 💰 فروش کل: {total_sales:,} تومان\n"
        f"┣ 💶 فروش امروز: {today_sales:,} تومان\n"
        f"┣ 💸 فروش دیروز: {yesterday_sales:,} تومان\n"
        f"┣ 💰 فروش این هفته: {week_sales:,} تومان\n"
        f"┗ 💳 فروش این ماه: {month_sales:,} تومان"
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بروزرسانی آمار", callback_data="refresh_stats", style="primary")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer("✅ آمار بروزرسانی شد", show_alert=False)


@dp.message(Command("debug_stats"))
async def debug_stats(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ دسترسی ندارید!")
    
    import sqlite3
    conn = query.connect_data_users()
    cursor = conn.cursor()
    
    text = "📊 **دیباگ آمار ربات**\n\n"
    
    # 1. بررسی تاریخ‌های ثبت نام کاربران
    cursor.execute("SELECT user_id, user_join_date FROM users ORDER BY user_join_date DESC LIMIT 10")
    users = cursor.fetchall()
    
    text += "**📅 آخرین تاریخ‌های ثبت نام کاربران:**\n"
    for user in users:
        text += f"• `{user[0]}` - {user[1]}\n"
    
    # 2. بررسی تعداد کل کاربران
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    text += f"\n**👥 تعداد کل کاربران:** {total_users}\n"
    
    # 3. بررسی تاریخ امروز در کوئری
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    text += f"\n**📅 تاریخ امروز (میلادی):** `{today}`\n"
    
    # 4. بررسی عضویت امروز با کوئری مستقیم
    cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(user_join_date) = DATE(?)", (today,))
    today_count = cursor.fetchone()[0]
    text += f"**📅 عضویت امروز (مستقیم):** {today_count}\n"
    
    # 5. بررسی فاکتورهای پرداخت شده
    cursor.execute("SELECT id, user_id, amount, paid_at, status FROM invoices ORDER BY paid_at DESC LIMIT 10")
    invoices = cursor.fetchall()
    
    text += "\n**🧾 آخرین فاکتورهای پرداخت شده:**\n"
    for inv in invoices:
        text += f"• ID: {inv[0]} | کاربر: {inv[1]} | مبلغ: {inv[2]:,} | تاریخ: {inv[3]} | وضعیت: {inv[4]}\n"
    
    # 6. بررسی کل فروش
    cursor.execute("SELECT SUM(amount) FROM invoices WHERE status = 'paid'")
    total_sales = cursor.fetchone()[0] or 0
    text += f"\n**💰 کل فروش:** {total_sales:,} تومان\n"
    
    # 7. بررسی فروش امروز با کوئری مستقیم
    cursor.execute("SELECT SUM(amount) FROM invoices WHERE status = 'paid' AND DATE(paid_at) = DATE(?)", (today,))
    today_sales = cursor.fetchone()[0] or 0
    text += f"**💰 فروش امروز (مستقیم):** {today_sales:,} تومان\n"
    
    conn.close()
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(Command("check_dates"))
async def check_dates(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    import sqlite3
    conn = query.connect_data_users()
    cursor = conn.cursor()
    
    # بررسی فرمت تاریخ در دیتابیس
    cursor.execute("SELECT user_join_date FROM users LIMIT 1")
    sample_date = cursor.fetchone()
    
    text = "📅 **بررسی فرمت تاریخ:**\n\n"
    
    if sample_date:
        text += f"نمونه تاریخ از دیتابیس: `{sample_date[0]}`\n"
        text += f"نوع داده: {type(sample_date[0])}\n"
    
    # بررسی تاریخ امروز
    from datetime import datetime
    today = datetime.now()
    text += f"\nتاریخ امروز (میلادی): `{today.strftime('%Y-%m-%d')}`\n"
    text += f"تاریخ امروز (شمسی): `{query.get_tehran_jalali_date()}`\n"
    
    conn.close()
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(Command("check_db_dates"))
async def check_db_dates(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    conn = query.connect_data_users()
    cursor = conn.cursor()
    
    text = "📅 **بررسی تاریخ‌های دیتابیس**\n\n"
    
    # بررسی user_join_date
    cursor.execute("SELECT user_id, user_join_date FROM users ORDER BY user_join_date DESC LIMIT 5")
    users = cursor.fetchall()
    
    text += "**نمونه تاریخ‌های ثبت نام کاربران:**\n"
    for user in users:
        text += f"• کاربر {user[0]}: `{user[1]}`\n"
    
    # بررسی paid_at
    cursor.execute("SELECT id, paid_at FROM invoices WHERE status = 'paid' ORDER BY paid_at DESC LIMIT 5")
    invoices = cursor.fetchall()
    
    text += "\n**نمونه تاریخ‌های فاکتورها:**\n"
    for inv in invoices:
        text += f"• فاکتور {inv[0]}: `{inv[1]}`\n"
    
    conn.close()
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(Command("test_daily_stats"))
async def test_daily_stats(message: Message):
    if not is_admin(message.from_user.id):
        return
    
    import sqlite3
    from datetime import datetime, timedelta
    
    conn = query.connect_data_users()
    cursor = conn.cursor()
    
    today = datetime.now().strftime('%Y-%m-%d')
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    
    text = f"📊 **تست آمار روزانه**\n\n"
    text += f"📅 تاریخ امروز (میلادی): `{today}`\n"
    text += f"📅 تاریخ دیروز (میلادی): `{yesterday}`\n\n"
    
    # تست عضویت امروز
    cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(user_join_date) = DATE(?)", (today,))
    today_users = cursor.fetchone()[0]
    text += f"👥 عضویت امروز: {today_users}\n"
    
    # تست عضویت دیروز
    cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(user_join_date) = DATE(?)", (yesterday,))
    yesterday_users = cursor.fetchone()[0]
    text += f"👥 عضویت دیروز: {yesterday_users}\n"
    
    # تست فروش امروز
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM invoices WHERE status = 'paid' AND DATE(paid_at) = DATE(?)", (today,))
    today_sales = cursor.fetchone()[0]
    text += f"💰 فروش امروز: {today_sales:,} تومان\n"
    
    # تست فروش دیروز
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM invoices WHERE status = 'paid' AND DATE(paid_at) = DATE(?)", (yesterday,))
    yesterday_sales = cursor.fetchone()[0]
    text += f"💰 فروش دیروز: {yesterday_sales:,} تومان\n"
    
    conn.close()
    
    await message.answer(text, parse_mode="Markdown")
# ===========================================================================================================================
# ======================================================= تنظیمات ربات =====================================================
# ===========================================================================================================================
@dp.message(F.text == "تنظیمات")
async def settings_menu(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ شما دسترسی ندارید!")
    
    # دریافت تنظیمات فعلی
    card_number = query.get_setting("card_number") or "6219-8614-4384-7883"
    card_owner = query.get_setting("card_owner") or "محمد شفیع توکل نژاد"
    min_partner_deposit = query.get_setting("min_partner_deposit") or "300000"
    admin_id = query.get_setting("admin_id") or ""
    payment_channel_id = query.get_setting("payment_channel_id") or ""
    report_channel_id = query.get_setting("report_channel_id") or ""
    
    # فرمت مبلغ
    min_partner_deposit_formatted = f"{int(min_partner_deposit):,}" if min_partner_deposit.isdigit() else min_partner_deposit
    
    text = (
        f"⚙️ <b>تنظیمات ربات</b>\n\n"
        f"💳 <b>شماره کارت:</b>\n<code>{card_number}</code>\n\n"
        f"👤 <b>صاحب کارت:</b>\n{card_owner}\n\n"
        f"💰 <b>حداقل مبلغ واریز همکار:</b>\n{min_partner_deposit_formatted} تومان\n\n"
        f"👑 <b>آیدی ادمین (بدون @):</b>\n<code>{admin_id if admin_id else 'تنظیم نشده'}</code>\n\n"
        f"📡 <b>آیدی کانال پرداخت:</b>\n<code>{payment_channel_id if payment_channel_id else 'تنظیم نشده'}</code>\n\n"
        f"📊 <b>آیدی کانال گزارشات:</b>\n<code>{report_channel_id if report_channel_id else 'تنظیم نشده'}</code>\n\n"
        f"📌 برای تغییر هر گزینه، روی دکمه مربوطه کلیک کنید."
    )
    
    # دکمه‌های تنظیمات (هر ردیف 2 دکمه)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💳 شماره کارت", callback_data="setting_card_number"),
                InlineKeyboardButton(text="👤 صاحب کارت", callback_data="setting_card_owner")
            ],
            [
                InlineKeyboardButton(text="💰 حداقل مبلغ همکار", callback_data="setting_min_partner_deposit"),
                InlineKeyboardButton(text="👑 آیدی ادمین", callback_data="setting_admin_id")
            ],
            [
                InlineKeyboardButton(text="📡 کانال پرداخت", callback_data="setting_payment_channel"),
                InlineKeyboardButton(text="📊 کانال گزارشات", callback_data="setting_report_channel")
            ],
            [InlineKeyboardButton(text="🔙 بازگشت به مدیریت", callback_data="back_to_management", style="danger")]
        ]
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data.startswith("setting_"))
async def edit_setting(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    setting_key = callback.data.replace("setting_", "")
    
    setting_names = {
        "card_number": "شماره کارت",
        "card_owner": "صاحب کارت",
        "min_partner_deposit": "حداقل مبلغ واریز همکار",
        "admin_id": "آیدی ادمین",
        "payment_channel": "آیدی کانال پرداخت",
        "report_channel": "آیدی کانال گزارشات"
    }
    
    setting_name = setting_names.get(setting_key, setting_key)
    
    # ذخیره وضعیت برای دریافت مقدار جدید
    waiting_for_setting[callback.from_user.id] = setting_key
    
    current_value = query.get_setting(setting_key) or "تنظیم نشده"
    
    # فرمت نمایش برای مبلغ
    if setting_key == "min_partner_deposit" and current_value != "تنظیم نشده" and current_value.isdigit():
        current_value = f"{int(current_value):,} تومان"
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_setting", style="danger")]
        ]
    )
    
    await callback.message.edit_text(
        f"✏️ <b>تغییر {setting_name}</b>\n\n"
        f"📌 مقدار فعلی:\n<code>{current_value}</code>\n\n"
        f"لطفاً مقدار جدید را ارسال کنید:",
        reply_markup=kb,
        parse_mode="HTML"
    )
    await callback.answer()


@dp.message(lambda m: waiting_for_setting.get(m.from_user.id))
async def handle_new_setting_value(message: Message):
    user_id = message.from_user.id
    setting_key = waiting_for_setting.pop(user_id)
    
    new_value = message.text.strip()
    
    # اعتبارسنجی بر اساس نوع تنظیمات
    if setting_key == "min_partner_deposit":
        # حذف کاما و فاصله
        new_value = new_value.replace(",", "").replace(" ", "")
        if not new_value.isdigit():
            await message.answer("❌ لطفاً یک عدد معتبر وارد کنید!\nمثال: 300000")
            return
        new_value = str(int(new_value))  # حذف صفرهای اضافی
    
    elif setting_key == "admin_id":
        # حذف @ اگر کاربر با @ فرستاد
        if new_value.startswith("@"):
            new_value = new_value[1:]
    
    elif setting_key in ["payment_channel", "report_channel"]:
        # باید عدد باشد (آیدی کانال)
        if not new_value.lstrip('-').isdigit():
            await message.answer("❌ لطفاً آیدی عددی معتبر وارد کنید!\nمثال: -1001234567890")
            return
    
    # ذخیره در دیتابیس
    query.set_setting(setting_key, new_value)
    
    setting_names = {
        "card_number": "شماره کارت",
        "card_owner": "صاحب کارت",
        "min_partner_deposit": "حداقل مبلغ واریز همکار",
        "admin_id": "آیدی ادمین",
        "payment_channel": "آیدی کانال پرداخت",
        "report_channel": "آیدی کانال گزارشات"
    }
    
    setting_name = setting_names.get(setting_key, setting_key)
    
    await message.answer(f"✅ {setting_name} با موفقیت تغییر کرد!\n\nمقدار جدید:\n<code>{new_value}</code>", parse_mode="HTML")
    
    # حذف پیام عددی کاربر
    try:
        await message.delete()
    except:
        pass


@dp.callback_query(F.data == "cancel_setting")
async def cancel_setting(callback: CallbackQuery):
    user_id = callback.from_user.id
    waiting_for_setting.pop(user_id, None)
    
    await callback.message.edit_text("❌ عملیات تغییر لغو شد.")
    await callback.answer()



# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ================================
# دکمه بخش ادمین ها
# ================================
@dp.message(F.text == "بخش ادمین ها")
async def admin_section_start(message: Message):

    if not is_manager(message.from_user.id):
        return await message.answer(
            "❌ شما به مدیریت دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

    admins = query.get_admin()

    text = "👮‍♂️ بخش مدیریت ادمین‌ها\n\n"

    if admins:
        text += "📋 لیست ادمین‌ها:\n\n"
        for admin in admins:
            text += f"• `{admin}`\n"
    else:
        text += "⚠️ هیچ ادمینی ثبت نشده است."

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن ادمین", callback_data="add_admin", icon_custom_emoji_id="5346004239246183111", style="success")],
            [InlineKeyboardButton(text="حذف ادمین", callback_data="delete_admin", icon_custom_emoji_id="5346176879751612829", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_admins", icon_custom_emoji_id="5346269127059196142", style="primary")],
        ]
    )

    await message.answer(text, reply_markup=kb, parse_mode="Markdown")
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
@dp.message(F.text == "مدیریت کاربران")
async def user_management_start(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ شما دسترسی ندارید!")
    
    text = (
        "👥 **مدیریت کاربران**\n\n"
        "لطفاً آیدی عددی کاربر مورد نظر را وارد کنید:\n\n"
        "📌 **نحوه پیدا کردن آیدی عددی:**\n"
        "• کاربر می‌تواند از طریق ربات و دستور /id آیدی خود را دریافت کند\n"
        "• یا در پیام‌های فوروارد شده از کاربر، آیدی عددی نمایش داده می‌شود\n\n"
        "⚠️ توجه: آیدی عددی را بدون @ و فقط اعداد وارد کنید."
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بخش همکار ها", callback_data="partners"),
            InlineKeyboardButton(text="بخش VIP ها", callback_data="vip_users")],
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_user_management", style="danger")],
        ]
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")
    waiting_for_user_management[message.from_user.id] = True


@dp.callback_query(F.data == "users_manage")
async def user_management_start(callback: CallbackQuery):
    text = (
        "👥 **مدیریت کاربران**\n\n"
        "لطفاً آیدی عددی کاربر مورد نظر را وارد کنید:\n\n"
        "📌 **نحوه پیدا کردن آیدی عددی:**\n"
        "• کاربر می‌تواند از طریق ربات و دستور /id آیدی خود را دریافت کند\n"
        "• یا در پیام‌های فوروارد شده از کاربر، آیدی عددی نمایش داده می‌شود\n\n"
        "⚠️ توجه: آیدی عددی را بدون @ و فقط اعداد وارد کنید."
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بخش همکار ها", callback_data="partners"),
             InlineKeyboardButton(text="بخش VIP ها", callback_data="vip_users")],
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_user_management", style="danger")],
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    waiting_for_user_management[callback.from_user.id] = True
    await callback.answer()


@dp.message(lambda m: waiting_for_user_management.get(m.from_user.id))
async def get_user_for_management(message: Message):
    admin_id = message.from_user.id
    
    if not message.text.isdigit():
        return await message.answer("❌ لطفاً آیدی عددی معتبر وارد کنید!", reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_user_management", style="danger")]]
        ))
    
    user_id = int(message.text)
    
    # بررسی وجود کاربر در دیتابیس
    if not query.user_exists(user_id):
        return await message.answer(
            f"❌ کاربر با آیدی `{user_id}` یافت نشد!\n\n"
            f"مطمئن شوید کاربر ربات را /start کرده باشد.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 تلاش مجدد", callback_data="retry_user_management", style="primary")],
                    [InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_user_management", style="danger")]
                ]
            )
        )
    
    # ذخیره آیدی کاربر برای ادامه
    waiting_for_user_management[admin_id] = False
    waiting_for_user_management[f"user_{admin_id}"] = user_id
    
    # دریافت اطلاعات کاربر
    wallet = query.get_wallet(user_id)
    username = ""
    try:
        user_info = await bot.get_chat(user_id)
        username = f"@{user_info.username}" if user_info.username else "ندارد"
    except:
        username = "ندارد"
    
    # دریافت تعداد اشتراک‌ها
    subscriptions_count = query.get_user_subscriptions_count(user_id)
    
    is_admin_user = "✅" if query.is_admin(user_id) else "❌"
    is_vip_user = "✅" if query.is_vip(user_id) else "❌"
    is_partner_user = "✅" if query.is_partner(user_id) else "❌"
    
    text = (
        f"👤 **اطلاعات کاربر**\n\n"
        f"🆔 آیدی عددی: <code>{user_id}</code>\n"
        f"📝 نام کاربری: <code>{username}</code>\n"
        f"💰 موجودی: <code>{wallet:,}</code> تومان\n"
        f"📦 تعداد اشتراک‌ها: <code>{subscriptions_count}</code>\n\n"
        f"👑 ادمین: {is_admin_user}\n"
        f"⭐ VIP: {is_vip_user}\n"
        f"🤝 همکار: {is_partner_user}\n\n"
        f"لطفاً عملیات مورد نظر را انتخاب کنید:"
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data=f"user_add_wallet_{user_id}", style="success")],
            [InlineKeyboardButton(text="💸 کاهش موجودی", callback_data=f"user_remove_wallet_{user_id}", style="danger")],
            [InlineKeyboardButton(text="📦 لیست اشتراک‌ها", callback_data=f"user_subscriptions_list_{user_id}", style="primary")],
            [InlineKeyboardButton(text="👑 تغییر وضعیت ادمین", callback_data=f"user_toggle_admin_{user_id}")],
            [InlineKeyboardButton(text="⭐ تغییر وضعیت VIP", callback_data=f"user_toggle_vip_{user_id}")],
            [InlineKeyboardButton(text="🤝 تغییر وضعیت همکار", callback_data=f"user_toggle_partner_{user_id}")],
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_user_management", style="danger")]
        ]
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")
    del waiting_for_user_management[admin_id]


@dp.callback_query(F.data.startswith("user_subscriptions_list_"))
async def user_subscriptions_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    target_user_id = int(callback.data.split("_")[3])
    
    # دریافت لیست اشتراک‌های کاربر
    subscriptions = query.get_all_user_subscriptions(target_user_id)
    
    if not subscriptions:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔙 بازگشت به مدیریت کاربر", callback_data=f"back_to_user_{target_user_id}")]
            ]
        )
        await callback.message.edit_text(
            f"📦 **لیست اشتراک‌های کاربر**\n\n"
            f"🆔 کاربر: <code>{target_user_id}</code>\n\n"
            f"❌ این کاربر هیچ اشتراکی ندارد!",
            reply_markup=kb,
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    # ساخت متن و دکمه‌ها
    text = f"📦 **لیست اشتراک‌های کاربر**\n\n"
    text += f"🆔 کاربر: <code>{target_user_id}</code>\n"
    text += f"📊 تعداد کل: {len(subscriptions)}\n\n"
    
    buttons = []
    for sub in subscriptions:
        # وضعیت اشتراک با ایموجی
        status_emoji = "✅" if sub.get('status') == 'active' else "❌"
        expiry_date = sub.get('expiry_date', 'نامشخص')
        
        # محدود کردن طول نام
        name = sub.get('name', 'بدون نام')
        if len(name) > 20:
            name = name[:17] + "..."
        
        buttons.append([
            InlineKeyboardButton(
                text=f"{status_emoji} {name} | {expiry_date}",
                callback_data=f"admin_manage_sub_{sub['id']}_{target_user_id}"
            )
        ])
    
    buttons.append([InlineKeyboardButton(text="🔙 بازگشت به مدیریت کاربر", callback_data=f"back_to_user_{target_user_id}", style="danger")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data.startswith("admin_manage_sub_"))
async def admin_manage_subscription(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    parts = callback.data.split("_")
    sub_id = int(parts[3])
    target_user_id = int(parts[4])
    
    # دریافت اطلاعات اشتراک از دیتابیس
    sub_info = query.get_subscription_by_id(sub_id)
    
    if not sub_info:
        await callback.message.edit_text(
            f"❌ اشتراک مورد نظر یافت نشد!\n\n"
            f"احتمالاً قبلاً حذف شده است.",
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    panel_username = sub_info.get('panel_username')
    sub_name = sub_info.get('name', 'بدون نام')
    sub_link = sub_info.get('sub_link', '')
    status = sub_info.get('status', 'unknown')
    purchase_date = sub_info.get('purchase_date', 'نامشخص')
    expiry_date = sub_info.get('expiry_date', 'نامشخص')
    price = sub_info.get('price', 0)
    size = sub_info.get('size', 'نامشخص')
    
    # تبدیل تاریخ‌ها
    purchase_date_display = reverse_date(purchase_date)
    expiry_date_display = reverse_date(expiry_date)
    status_emoji = "✅" if status == 'active' else "❌"
    
    text = (
        f"📦 **مدیریت اشتراک (ادمین)**\n\n"
        f"👤 کاربر: <code>{target_user_id}</code>\n"
        f"📛 نام: <b>{sub_name}</b>\n"
        f"🆔 نام در پنل: <code>{panel_username if panel_username else 'ندارد'}</code>\n"
        f"📦 حجم: {size}\n"
        f"💰 مبلغ: {price:,} تومان\n"
        f"📅 تاریخ خرید: {purchase_date_display}\n"
        f"⏰ تاریخ پایان: {expiry_date_display}\n"
        f"┣ {status_emoji} وضعیت: {'فعال' if status == 'active' else 'غیرفعال'}\n\n"
        f"🔗 لینک ساب:\n<code>{sub_link}</code>\n\n"
        f"⚠️ حذف اشتراک از پنل و دیتابیس غیرقابل بازگشت است!"
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🗑 حذف از پنل و دیتابیس", callback_data=f"admin_delete_sub_{sub_id}_{target_user_id}", style="danger")],
            [InlineKeyboardButton(text="🗑 فقط حذف از دیتابیس", callback_data=f"admin_delete_sub_db_only_{sub_id}_{target_user_id}", style="danger")],
            [InlineKeyboardButton(text="🔙 بازگشت به لیست اشتراک‌ها", callback_data=f"user_subscriptions_list_{target_user_id}")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data.startswith("admin_delete_sub_"))
async def admin_delete_subscription(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    parts = callback.data.split("_")
    
    # تشخیص نوع حذف
    if len(parts) >= 5 and parts[3] == "db":
        # فقط حذف از دیتابیس
        sub_id = int(parts[4])
        target_user_id = int(parts[5])
        delete_from_panel = False
    else:
        # حذف کامل از پنل و دیتابیس
        sub_id = int(parts[3])
        target_user_id = int(parts[4])
        delete_from_panel = True
    
    # دریافت اطلاعات اشتراک
    sub_info = query.get_subscription_by_id(sub_id)
    
    if not sub_info:
        await callback.message.edit_text(
            f"❌ اشتراک مورد نظر یافت نشد!\n\n"
            f"احتمالاً قبلاً حذف شده است.",
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    panel_username = sub_info.get('panel_username')
    sub_name = sub_info.get('name', 'بدون نام')
    
    result_text = ""
    
    # حذف از پنل (اگر بخواهیم)
    if delete_from_panel and panel_username:
        try:
            headers = {
                "Authorization": f"Bearer {PANEL_TOKEN}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.delete(
                    f"{PANEL_URL}/api/user/{panel_username}",
                    headers=headers,
                    ssl=False
                ) as response:
                    if response.status in [200, 204]:
                        result_text += f"✅ حذف از پنل: موفق\n"
                        print(f"✅ کاربر {panel_username} از پنل حذف شد")
                    elif response.status == 404:
                        result_text += f"⚠️ کاربر در پنل یافت نشد (حذف فقط از دیتابیس)\n"
                    else:
                        text = await response.text()
                        result_text += f"❌ خطا در حذف از پنل: {response.status}\n"
        except Exception as e:
            result_text += f"❌ خطا در حذف از پنل: {str(e)}\n"
    elif delete_from_panel and not panel_username:
        result_text += f"⚠️ این اشتراک نام کاربری در پنل ندارد، فقط از دیتابیس حذف می‌شود\n"
    
    # حذف از دیتابیس
    success = query.delete_subscription_by_id(sub_id)
    if success:
        result_text += f"✅ حذف از دیتابیس: موفق\n"
    else:
        result_text += f"❌ خطا در حذف از دیتابیس\n"
    
    # نتیجه نهایی
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 بازگشت به لیست اشتراک‌ها", callback_data=f"user_subscriptions_list_{target_user_id}")],
            [InlineKeyboardButton(text="🏠 بازگشت به مدیریت کاربر", callback_data=f"back_to_user_{target_user_id}")]
        ]
    )
    
    await callback.message.edit_text(
        f"📦 **نتیجه حذف اشتراک**\n\n"
        f"📛 نام: {sub_name}\n"
        f"🆔 نام در پنل: {panel_username if panel_username else 'ندارد'}\n\n"
        f"{result_text}",
        reply_markup=kb,
        parse_mode="HTML"
    )
    await callback.answer("✅ اشتراک حذف شد!", show_alert=True)



@dp.callback_query(F.data.startswith("back_to_user_"))
async def back_to_user_management_from_list(callback: CallbackQuery):
    # بررسی کنید که آیا عددی در دیتا وجود دارد یا نه
    parts = callback.data.split("_")
    
    # اگر فقط "back_to_user_management" باشد، به منوی اصلی مدیریت برگرد
    if len(parts) < 3 or parts[3] == "management":
        # برگشت به منوی مدیریت کاربران
        await user_management_start(callback)
        return
    
    try:
        target_user_id = int(parts[3])
    except ValueError:
        # اگر نتونست عدد بگیره، به منوی اصلی مدیریت برگرد
        await user_management_start(callback)
        return
    
    admin_id = callback.from_user.id
    
    # دریافت اطلاعات کاربر
    wallet = query.get_wallet(target_user_id)
    username = ""
    try:
        user_info = await bot.get_chat(target_user_id)
        username = f"@{user_info.username}" if user_info.username else "ندارد"
    except:
        username = "ندارد"
    
    subscriptions_count = query.get_user_subscriptions_count(target_user_id)
    
    is_admin_user = "✅" if query.is_admin(target_user_id) else "❌"
    is_vip_user = "✅" if query.is_vip(target_user_id) else "❌"
    is_partner_user = "✅" if query.is_partner(target_user_id) else "❌"
    
    text = (
        f"👤 **اطلاعات کاربر**\n\n"
        f"🆔 آیدی عددی: <code>{target_user_id}</code>\n"
        f"📝 نام کاربری: <code>{username}</code>\n"
        f"💰 موجودی: <code>{wallet:,}</code> تومان\n"
        f"📦 تعداد اشتراک‌ها: <code>{subscriptions_count}</code>\n\n"
        f"👑 ادمین: {is_admin_user}\n"
        f"⭐ VIP: {is_vip_user}\n"
        f"🤝 همکار: {is_partner_user}\n\n"
        f"لطفاً عملیات مورد نظر را انتخاب کنید:"
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data=f"user_add_wallet_{target_user_id}", style="success")],
            [InlineKeyboardButton(text="💸 کاهش موجودی", callback_data=f"user_remove_wallet_{target_user_id}", style="danger")],
            [InlineKeyboardButton(text="📦 لیست اشتراک‌ها", callback_data=f"user_subscriptions_list_{target_user_id}", style="primary")],
            [InlineKeyboardButton(text="👑 تغییر وضعیت ادمین", callback_data=f"user_toggle_admin_{target_user_id}")],
            [InlineKeyboardButton(text="⭐ تغییر وضعیت VIP", callback_data=f"user_toggle_vip_{target_user_id}")],
            [InlineKeyboardButton(text="🤝 تغییر وضعیت همکار", callback_data=f"user_toggle_partner_{target_user_id}")],
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_user_management", style="danger")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data == "retry_user_management")
async def retry_user_management(callback: CallbackQuery):
    admin_id = callback.from_user.id
    waiting_for_user_management[admin_id] = True
    await callback.message.delete()
    await user_management_start(callback.message)
    await callback.answer()


@dp.callback_query(F.data == "cancel_user_management")
async def cancel_user_management(callback: CallbackQuery):
    admin_id = callback.from_user.id
    
    # پاک کردن وضعیت‌های انتظار
    waiting_for_user_management.pop(admin_id, None)
    waiting_for_user_management.pop(f"user_{admin_id}", None)
    waiting_for_wallet_amount.pop(admin_id, None)
    wallet_action.pop(admin_id, None)
    
    # ساخت منوی مدیریت برای برگشت
    
    
    await callback.message.answer(
        "ادمین گرامی به پنل مدیریت خوش آمدید، "
        "برای انجام عملیات مورد نظر یکی از دکمه های منو را انتخاب کنید."
    )
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.answer("❌ عملیات مدیریت کاربر لغو شد")


@dp.callback_query(F.data == "back_to_user_management")
async def back_to_user_management(callback: CallbackQuery):
    admin_id = callback.from_user.id
    waiting_for_user_management[admin_id] = True
    await callback.message.delete()
    await user_management_start(callback.message)
    await callback.answer()


@dp.callback_query(F.data.startswith("user_add_wallet_"))
async def user_add_wallet_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[3])
    admin_id = callback.from_user.id
    
    waiting_for_wallet_amount[admin_id] = user_id
    wallet_action[admin_id] = "add"
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_wallet_action", style="danger")]
        ]
    )
    
    await callback.message.edit_text(
        f"💰 **افزایش موجودی کاربر**\n\n"
        f"🆔 آیدی کاربر: `{user_id}`\n\n"
        f"لطفاً مبلغ مورد نظر برای **افزایش** را به تومان وارد کنید:\n\n"
        f"📌 مثال: `50000`",
        parse_mode="HTML",
        reply_markup=kb
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("user_remove_wallet_"))
async def user_remove_wallet_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[3])
    admin_id = callback.from_user.id
    
    waiting_for_wallet_amount[admin_id] = user_id
    wallet_action[admin_id] = "remove"
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_wallet_action", style="danger")]
        ]
    )
    
    await callback.message.edit_text(
        f"💸 **کاهش موجودی کاربر**\n\n"
        f"🆔 آیدی کاربر: `{user_id}`\n"
        f"💰 موجودی فعلی: `{query.get_wallet(user_id):,}` تومان\n\n"
        f"لطفاً مبلغ مورد نظر برای **کاهش** را به تومان وارد کنید:\n\n"
        f"📌 مثال: `30000`",
        parse_mode="HTML",
        reply_markup=kb
    )
    await callback.answer()


@dp.message(lambda m: waiting_for_wallet_amount.get(m.from_user.id))
async def handle_wallet_amount(message: Message):
    admin_id = message.from_user.id
    user_id = waiting_for_wallet_amount.get(admin_id)
    action = wallet_action.get(admin_id)
    
    if not user_id or not action:
        return
    
    amount_text = message.text.strip()
    amount_text = amount_text.replace(",", "").replace(" ", "")
    
    if not amount_text.isdigit():
        return await message.answer("❌ لطفاً فقط عدد انگلیسی وارد کنید!\nمثال: `50000`", parse_mode="Markdown")
    
    amount = int(amount_text)
    
    if amount <= 0:
        return await message.answer("❌ مبلغ باید بزرگتر از صفر باشد!")
    
    current_wallet = query.get_wallet(user_id)
    
    if action == "add":
        query.add_wallet(user_id, amount)
        new_wallet = current_wallet + amount
        action_text = "افزایش"
        action_emoji = "💰"
    else:  # remove
        if amount > current_wallet:
            return await message.answer(
                f"❌ موجودی کاربر کافی نیست!\n\n"
                f"💰 موجودی فعلی: `{current_wallet:,}` تومان\n"
                f"💸 مبلغ کاهش: `{amount:,}` تومان\n\n"
                f"لطفاً مبلغ کمتری وارد کنید.",
                parse_mode="Markdown"
            )
        query.add_wallet(user_id, -amount)
        new_wallet = current_wallet - amount
        action_text = "کاهش"
        action_emoji = "💸"
    
    # ثبت فاکتور برای تغییر موجودی
    username = ""
    try:
        user_info = await bot.get_chat(user_id)
        username = user_info.username or ""
    except:
        pass
    
    invoice_id = query.add_invoice(
        user_id=user_id,
        username=username,
        amount=amount,
        payment_method=f"admin_{action}",
        subscription_id=None
    )
    
    # اطلاع به کاربر
    try:
        await bot.send_message(
            user_id,
            f"{action_emoji} **تغییر موجودی کیف پول**\n\n"
            f"مبلغ {action_text} یافته: `{amount:,}` تومان\n"
            f"💰 موجودی جدید: `{new_wallet:,}` تومان\n"
            f"🧾 کد فاکتور: `{invoice_id}`\n\n"
            f"توسط ادمین انجام شد.",
            parse_mode="HTML"
        )
    except:
        pass
    
    # پاک کردن وضعیت
    waiting_for_wallet_amount.pop(admin_id, None)
    wallet_action.pop(admin_id, None)
    waiting_for_user_management.pop(admin_id, None)
    waiting_for_user_management.pop(f"user_{admin_id}", None)
    
    # نمایش پیام موفقیت
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 مدیریت کاربران", callback_data="back_to_user_management", style="primary")],
            [InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="back_to_main_menu", style="danger")]
        ]
    )
    
    await message.answer(
        f"✅ **موجودی کاربر با موفقیت {action_text} یافت!**\n\n"
        f"🆔 آیدی کاربر: `{user_id}`\n"
        f"💰 مبلغ {action_text}: `{amount:,}` تومان\n"
        f"💰 موجودی جدید: `{new_wallet:,}` تومان\n"
        f"🧾 کد فاکتور: `{invoice_id}`",
        parse_mode="HTML",
        reply_markup=kb
    )
    
    try:
        await message.delete()
    except:
        pass


@dp.callback_query(F.data == "cancel_wallet_action")
async def cancel_wallet_action(callback: CallbackQuery):
    admin_id = callback.from_user.id
    user_id = waiting_for_wallet_amount.get(admin_id)
    
    waiting_for_wallet_amount.pop(admin_id, None)
    wallet_action.pop(admin_id, None)
    
    if user_id:
        waiting_for_user_management[admin_id] = False
        waiting_for_user_management[f"user_{admin_id}"] = user_id
        
        # بازگشت به منوی مدیریت کاربر
        wallet = query.get_wallet(user_id)
        username = ""
        try:
            user_info = await bot.get_chat(user_id)
            username = f"@{user_info.username}" if user_info.username else "ندارد"
        except:
            username = "ندارد"
        
        text = (
            f"👤 **اطلاعات کاربر**\n\n"
            f"🆔 آیدی عددی: `{user_id}`\n"
            f"📝 نام کاربری: {username}\n"
            f"💰 موجودی: `{wallet:,}` تومان\n\n"
            f"لطفاً عملیات مورد نظر را انتخاب کنید:"
        )
        
        kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data=f"user_add_wallet_{user_id}", style="success")],
            [InlineKeyboardButton(text="💸 کاهش موجودی", callback_data=f"user_remove_wallet_{user_id}", style="danger")],
            [InlineKeyboardButton(text="👑 تغییر وضعیت ادمین", callback_data=f"user_toggle_admin_{user_id}")],
            [InlineKeyboardButton(text="⭐ تغییر وضعیت VIP", callback_data=f"user_toggle_vip_{user_id}")],
            [InlineKeyboardButton(text="🤝 تغییر وضعیت همکار", callback_data=f"user_toggle_partner_{user_id}")],
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_user_management", style="danger")]
        ]
    )
        
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    else:
        await callback.message.edit_text("❌ عملیات لغو شد.")
    
    await callback.answer()








@dp.callback_query(F.data.startswith("user_toggle_admin_"))
async def user_toggle_admin(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[3])
    admin_id = callback.from_user.id
    
    current_status = query.is_admin(user_id)
    
    if current_status:
        query.delete_admin(user_id)
        new_status = "حذف شد"
        status_emoji = "❌"
    else:
        query.insert_admin(user_id)
        new_status = "افزوده شد"
        status_emoji = "✅"
    
    await callback.answer(f"✅ وضعیت ادمین {new_status}", show_alert=True)
    
    # بازگشت به منوی مدیریت کاربر
    await show_user_info(callback.message, user_id, admin_id)


@dp.callback_query(F.data.startswith("user_toggle_vip_"))
async def user_toggle_vip(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[3])
    admin_id = callback.from_user.id
    
    current_status = query.is_vip(user_id)
    
    if current_status:
        query.delete_vip_user(user_id)
        new_status = "حذف شد"
        status_emoji = "❌"
    else:
        query.insert_vip_user(user_id)
        new_status = "افزوده شد"
        status_emoji = "✅"
    
    await callback.answer(f"✅ وضعیت VIP {new_status}", show_alert=True)
    
    # بازگشت به منوی مدیریت کاربر
    await show_user_info(callback.message, user_id, admin_id)


@dp.callback_query(F.data.startswith("user_toggle_partner_"))
async def user_toggle_partner(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[3])
    admin_id = callback.from_user.id
    
    current_status = query.is_partner(user_id)
    
    if current_status:
        query.remove_partner(user_id)
        new_status = "حذف شد"
        status_emoji = "❌"
    else:
        query.add_partner(user_id)
        new_status = "افزوده شد"
        status_emoji = "✅"
    
    await callback.answer(f"✅ وضعیت همکار {new_status}", show_alert=True)
    
    # بازگشت به منوی مدیریت کاربر
    await show_user_info(callback.message, user_id, admin_id)


async def show_user_info(message, user_id, admin_id):
    """نمایش اطلاعات کاربر (تابع کمکی)"""
    wallet = query.get_wallet(user_id)
    username = ""
    try:
        user_info = await bot.get_chat(user_id)
        username = f"@{user_info.username}" if user_info.username else "ندارد"
    except:
        username = "ندارد"
    
    is_admin_user = "✅" if query.is_admin(user_id) else "❌"
    is_vip_user = "✅" if query.is_vip(user_id) else "❌"
    is_partner_user = "✅" if query.is_partner(user_id) else "❌"
    
    text = (
        f"👤 **اطلاعات کاربر**\n\n"
        f"🆔 آیدی عددی: `{user_id}`\n"
        f"📝 نام کاربری: {username}\n"
        f"💰 موجودی: `{wallet:,}` تومان\n\n"
        f"👑 ادمین: {is_admin_user}\n"
        f"⭐ VIP: {is_vip_user}\n"
        f"🤝 همکار: {is_partner_user}\n\n"
        f"لطفاً عملیات مورد نظر را انتخاب کنید:"
    )
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💰 افزایش موجودی", callback_data=f"user_add_wallet_{user_id}", style="success")],
            [InlineKeyboardButton(text="💸 کاهش موجودی", callback_data=f"user_remove_wallet_{user_id}", style="danger")],
            [InlineKeyboardButton(text="👑 تغییر وضعیت ادمین", callback_data=f"user_toggle_admin_{user_id}")],
            [InlineKeyboardButton(text="⭐ تغییر وضعیت VIP", callback_data=f"user_toggle_vip_{user_id}")],
            [InlineKeyboardButton(text="🤝 تغییر وضعیت همکار", callback_data=f"user_toggle_partner_{user_id}")],
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_user_management", style="danger")]
        ]
    )
    
    try:
        await message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except:
        await message.answer(text, reply_markup=kb, parse_mode="HTML")
# ===========================================================================================================================
# ===========================================================================================================================
# ==========================================================================================================================
# =======================================================
# بخش همکار ها (کال‌بک)
# =======================================================
@dp.callback_query(F.data == "partners")
async def partner_section_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    admin_id = callback.from_user.id
    
    waiting_for_user_management.pop(admin_id, None)
    waiting_for_user_management.pop(f"user_{admin_id}", None)
    waiting_for_wallet_amount.pop(admin_id, None)
    wallet_action.pop(admin_id, None)

    # چک کردن دسترسی با is_admin
    if not is_admin(user_id):
        return await callback.answer("❌ شما دسترسی مدیریت ندارید!", show_alert=True)
    
    partners = query.get_partners()
    
    text = "🤝 بخش مدیریت همکارها\n\n"
    
    if partners:
        text += "📋 لیست همکارها:\n\n"
        for idx, partner in enumerate(partners, 1):
            text += f"{idx}. • <code>{partner}</code>\n"
    else:
        text += "⚠️ هیچ همکاری ثبت نشده است."
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن همکار", callback_data="add_partner", style="success")],
            [InlineKeyboardButton(text="حذف همکار", callback_data="delete_partner", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_partners", style="primary")],
            [InlineKeyboardButton(text="بازگشت به منوی مدیریت کاربران", callback_data="users_manage", icon_custom_emoji_id="5348027727188344540", style="danger")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


# ✅ دکمه بازگشت (درست تعریف شده)
back_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="cancel_partner_action", style="danger")]
    ]
)

@dp.callback_query(F.data == "add_partner")
async def add_partner_handler(callback: CallbackQuery):
    if not is_manager(callback.from_user.id):
        return await callback.message.answer(
            "❌ شما به این بخش دسترسی ندارید."
        )
    
    # پاک کردن پیام قبلی
    try:
        await callback.message.delete()
    except:
        pass
    
    waiting_for_partner[callback.from_user.id] = True
    await callback.message.answer("📥 لطفا آیدی عددی کاربر را برای افزودن به همکاران ارسال کنید:",reply_markup=back_kb)
    await callback.answer()



# ✅ حذف شد (این تابع دوبار تعریف شده بود - یکبار حذف شود)
@dp.callback_query(F.data == "delete_partner")
async def delete_partner_start(callback: CallbackQuery):
    if not is_manager(callback.from_user.id):
        return await callback.message.answer("❌ دسترسی ندارید")
    
    # پاک کردن پیام قبلی
    try:
        await callback.message.delete()
    except:
        pass

    waiting_for_delete_partner[callback.from_user.id] = True

    await callback.message.answer(
        "📥 آیدی همکاری که می‌خواهید حذف کنید را ارسال کنید:",
        reply_markup=back_kb
    )
    await callback.answer()


# ✅ هندلر دریافت آیدی برای حذف
@dp.message(lambda m: waiting_for_delete_partner.get(m.from_user.id))
async def handle_delete_partner_id(message: Message):
    user_id = message.from_user.id
    
    if not waiting_for_delete_partner.get(user_id):
        return
    
    if not message.text.isdigit():
        return await message.answer("❌ فقط آیدی عددی بفرست!")
    
    partner_id = int(message.text)
    
    # بررسی وجود کاربر در دیتابیس
    if not query.user_exists(partner_id):
        return await message.answer(
            f"❌ کاربر با آیدی `{partner_id}` در دیتابیس وجود ندارد!",
            parse_mode="Markdown"
        )
    
    # بررسی اینکه کاربر همکار باشد
    if not query.is_partner(partner_id):
        return await message.answer(
            f"⚠️ کاربر با آیدی `{partner_id}` همکار نیست!",
            reply_markup=back_kb,
            parse_mode="Markdown"
        )
    
    # حذف همکار
    success = query.remove_partner(partner_id)
    
    if success:
        # دریافت نام کاربری
        try:
            user_info = await bot.get_chat(partner_id)
            username = f"@{user_info.username}" if user_info.username else str(partner_id)
        except:
            username = str(partner_id)
        
        await message.answer(
            f"🗑 همکار با آیدی `{partner_id}` حذف شد!\n"
            f"👤 کاربر: {username}",
            reply_markup=back_kb,
            parse_mode="Markdown"
        )
    else:
        await message.answer(
            f"❌ خطا در حذف همکار با آیدی `{partner_id}`!",
            reply_markup=back_kb,
            parse_mode="Markdown"
        )
    
    # پاک کردن حالت انتظار
    del waiting_for_delete_partner[user_id]


@dp.callback_query(F.data == "refresh_partners")
async def refresh_partners(callback: CallbackQuery):
    if not is_manager(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید", show_alert=True)
    
    partners = query.get_partners()
    
    text = "🤝 بخش مدیریت همکارها\n\n"
    
    if partners:
        text += "📋 لیست همکارها:\n\n"
        for idx, partner in enumerate(partners, 1):
            text += f"{idx}. • `{partner}`\n"
    else:
        text += "⚠️ هیچ همکاری ثبت نشده است."
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن همکار", callback_data="add_partner", style="success")],
            [InlineKeyboardButton(text="حذف همکار", callback_data="delete_partner", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_partners", style="primary")]
        ]
    )
    
    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
        await callback.answer("✅ لیست بروزرسانی شد")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("🔄 لیست از قبل به‌روز بود")
        else:
            raise


# ✅ هندلر ترکیبی برای افزودن و حذف
@dp.message(lambda m: waiting_for_partner.get(m.from_user.id) or waiting_for_delete_partner.get(m.from_user.id))
async def handle_partner_id(message: Message):
    user_id = message.from_user.id
    
    # ================= ADD PARTNER =================
    if waiting_for_partner.get(user_id):
        if not message.text.isdigit():
            return await message.answer("❌ فقط آیدی عددی بفرست!", reply_markup=back_kb)
        
        partner_id = int(message.text)
        
        # بررسی وجود کاربر
        if not query.user_exists(partner_id):
            return await message.answer(
                "❌ کاربر مورد نظر یافت نشد!\n"
                "لطفاً مطمئن شوید کاربر ربات را /start کرده باشد.",
                reply_markup=back_kb
            )
        
        # بررسی اینکه کاربر از قبل همکار نباشد
        if query.is_partner(partner_id):
            return await message.answer(
                f"⚠️ کاربر با آیدی `{partner_id}` قبلاً همکار است!",
                parse_mode="Markdown",
                reply_markup=back_kb
            )
        
        query.add_partner(partner_id)
        
        # دریافت نام کاربری
        try:
            user_info = await bot.get_chat(partner_id)
            username = f"@{user_info.username}" if user_info.username else str(partner_id)
        except:
            username = str(partner_id)
        
        await message.answer(
            f"✅ همکار با آیدی `{partner_id}` اضافه شد!\n"
            f"👤 کاربر: {username}",
            parse_mode="Markdown"
        )
        del waiting_for_partner[user_id]
        return


@dp.callback_query(F.data == "cancel_partner_action")
async def cancel_partner_action(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # پاک کردن حالت انتظار
    waiting_for_partner.pop(user_id, None)
    waiting_for_delete_partner.pop(user_id, None)
    
    # برگشت به منوی همکارها
    partners = query.get_partners()
    text = "🤝 بخش مدیریت همکارها\n\n"
    
    if partners:
        text += "📋 لیست همکارها:\n\n"
        for idx, partner in enumerate(partners, 1):
            text += f"{idx}. • `{partner}`\n"
    else:
        text += "⚠️ هیچ همکاری ثبت نشده است."
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن همکار", callback_data="add_partner", style="success")],
            [InlineKeyboardButton(text="حذف همکار", callback_data="delete_partner", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_partners", style="primary")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer("❌ عملیات لغو شد")

# ===========================================================================================================================
# ===========================================================================================================================
# ============================
# دکمه بخش اشتراک ها
#=============================
@dp.message(F.text == "بخش اشتراک ها")
async def manage(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ شما به مدیریت دسترسی ندارید.")
    
    sub_1gig = query.get_sub_1gig()
    sub_10gig = query.get_sub_10gig()
    sub_30gig = query.get_sub_30gig()
    sub_60gig = query.get_sub_60gig()
    sub_100gig = query.get_sub_100gig()
    sub_200gig = query.get_sub_200gig()
    test_subs = query.get_test_subscriptions_count()
    
    text = "👮‍♂️ **بخش مدیریت اشتراک ها**\n\n"
    
    text += f"🎁 <b>اشتراک تست:</b> {test_subs} عدد\n"
    text += f"📦 <b>1 گیگ:</b> {len(sub_1gig) if sub_1gig else 0} عدد\n"
    text += f"📦 <b>10 گیگ:</b> {len(sub_10gig) if sub_10gig else 0} عدد\n"
    text += f"📦 <b>30 گیگ:</b> {len(sub_30gig) if sub_30gig else 0} عدد\n"
    text += f"📦 <b>60 گیگ:</b> {len(sub_60gig) if sub_60gig else 0} عدد\n"
    text += f"📦 <b>100 گیگ:</b> {len(sub_100gig) if sub_100gig else 0} عدد\n"
    text += f"📦 <b>200 گیگ:</b> {len(sub_200gig) if sub_200gig else 0} عدد\n"
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن اشتراک تست",icon_custom_emoji_id="5406756500108501710", style="success" , callback_data="add_test_sub")],
            [InlineKeyboardButton(text="افزودن اشتراک", icon_custom_emoji_id="5346004239246183111", style="success", callback_data="add_sub")],
            [InlineKeyboardButton(text="حذف اشتراک", icon_custom_emoji_id="5346176879751612829", style="danger", callback_data="delete_sub")],
            [InlineKeyboardButton(text="دیدن لیست", icon_custom_emoji_id="5346269127059196142", style="primary", callback_data="refresh_sub")]
        ]
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data == "add_test_sub")
async def add_test_sub_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!")
    
    await callback.message.answer(
        "🎁 **افزودن اشتراک تست**\n\n"
        "لطفاً لینک ساب تست را ارسال کنید:\n\n"
        "📌 مثال: `https://example.com/test/subscription`\n\n"
        "⚠️ توجه: این اشتراک فقط برای تست است و حجم محدودی دارد."
    )
    
    waiting_for_test_sub[callback.from_user.id] = True
    await callback.answer()


@dp.message(lambda m: waiting_for_test_sub.get(m.from_user.id))
async def get_test_sub_link(message: Message):
    user_id = message.from_user.id
    sub_link = message.text.strip()
    
    # اعتبارسنجی لینک
    if not sub_link.startswith(("http://", "https://")):
        await message.answer("❌ لینک نامعتبر! لطفاً با http:// یا https:// شروع شود.")
        return
    
    # ذخیره در دیتابیس
    success = query.add_test_subscription(sub_link, "")
    
    if success:
        await message.answer(f"✅ اشتراک تست با موفقیت اضافه شد!\n\n🔗 لینک:\n{sub_link}")
    else:
        await message.answer("❌ خطا در ذخیره‌سازی! لطفاً دوباره تلاش کنید.")
    
    waiting_for_test_sub.pop(user_id, None)



# =============================================================================================================
# =============================================================================================================
# =============================================================================================================
# =======================================================

#                           دکمه بخش VIP ها

# ========================================================

# =======================================================
# بخش VIP ها (کال‌بک)
# =======================================================
@dp.callback_query(F.data == "vip_users")
async def vip_section_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    admin_id = callback.from_user.id
    
    waiting_for_user_management.pop(admin_id, None)
    waiting_for_user_management.pop(f"user_{admin_id}", None)
    waiting_for_wallet_amount.pop(admin_id, None)
    wallet_action.pop(admin_id, None)

    # چک کردن دسترسی با is_admin
    if not is_admin(user_id):
        return await callback.answer("❌ شما دسترسی مدیریت ندارید!", show_alert=True)
    
    vip_users = query.get_vip_users()
    
    text = "👑 بخش مدیریت کاربران VIP\n\n"
    
    if vip_users:
        text += "📋 لیست کاربران VIP:\n\n"
        for idx, vip in enumerate(vip_users, 1):
            text += f"{idx}. • <code>{vip}</code>\n"
    else:
        text += "⚠️ هیچ کاربر VIP ثبت نشده است."
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن کاربر VIP", callback_data="add_vip", icon_custom_emoji_id="5346004239246183111", style="success")],
            [InlineKeyboardButton(text="حذف کاربر VIP", callback_data="delete_vip", icon_custom_emoji_id="5346176879751612829", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_vip", icon_custom_emoji_id="5346269127059196142", style="primary")],
            [InlineKeyboardButton(text="بازگشت به منوی مدیریت کاربران", callback_data="users_manage", icon_custom_emoji_id="5348027727188344540", style="danger")]
        ]
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


# ================================
# دکمه افزودن کاربر VIP
# ================================
@dp.callback_query(F.data == "add_vip")
async def add_vip_handler(callback: CallbackQuery):

    if not is_manager(callback.from_user.id):
        return await callback.message.answer(
            "❌ شما به این بخش دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

    waiting_for_vip[callback.from_user.id] = True
    await callback.message.answer("📥 لطفا آیدی عددی کاربر را برای افزودن به VIP ارسال کنید:")
    await callback.answer()


# ================================
# دکمه حذف کاربر VIP
# ================================
@dp.callback_query(F.data == "delete_vip")
async def delete_vip_start(callback: CallbackQuery):
    print(f"✅ دکمه حذف VIP زده شد توسط: {callback.from_user.id}")  # برای دیباگ
    
    if not is_manager(callback.from_user.id):
        return await callback.message.answer("❌ دسترسی ندارید")

    waiting_for_delete_vip[callback.from_user.id] = True
    await callback.message.answer("📥 آیدی کاربر VIP که می‌خواید حذف کنید را ارسال کنید:")
    await callback.answer()

    # ================================
# رفرش لیست VIP ها
# ================================
@dp.callback_query(F.data == "refresh_vip")
async def refresh_vip(callback: CallbackQuery):
    if not is_manager(callback.from_user.id):
        return await callback.answer("❌ دسترسی نداری", show_alert=True)

    vip_users = query.get_vip_users()

    text = "👑 بخش مدیریت کاربران VIP\n\n"

    if vip_users:
        text += "📋 لیست کاربران VIP:\n\n"
        for idx, vip in enumerate(vip_users, 1):
            text += f"{idx}. • `{vip}`\n"
    else:
        text += "⚠️ هیچ کاربر VIP ثبت نشده است."

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن کاربر VIP", callback_data="add_vip", icon_custom_emoji_id="5346004239246183111", style="success")],
            [InlineKeyboardButton(text="حذف کاربر VIP", callback_data="delete_vip", icon_custom_emoji_id="5346176879751612829", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_vip", icon_custom_emoji_id="5346269127059196142", style="primary")]
        ]
    )

    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
        await callback.answer("✅ لیست بروزرسانی شد")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("🔄 لیست از قبل به‌روز بود")
        else:
            raise


# ================================
# هندلر دریافت آیدی برای VIP
# ================================
# ================================
# هندلر دریافت آیدی برای VIP
# ================================
@dp.message(lambda m: waiting_for_vip.get(m.from_user.id) or waiting_for_delete_vip.get(m.from_user.id))
async def handle_vip_id(message: Message):

    user_id = message.from_user.id
    
    # ================= ADD VIP =================
    if waiting_for_vip.get(user_id):

        if not message.text.isdigit():
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="بازگشت", callback_data="cancel_vip_action", icon_custom_emoji_id="5348027727188344540", style="danger")]
                ]
            )
            return await message.answer("❌ فقط آیدی عددی بفرست!", reply_markup=kb)

        vip_id = int(message.text)
        
        # بررسی وجود کاربر در دیتابیس
        if not query.user_exists(vip_id):
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="بازگشت", callback_data="cancel_vip_action", icon_custom_emoji_id="5348027727188344540", style="danger")]
                ]
            )
            return await message.answer(
                "❌ کاربر مورد نظر یافت نشد!\n"
                "لطفاً مطمئن شوید کاربر ربات را /start کرده باشد.",
                reply_markup=kb
            )
        
        # بررسی اینکه کاربر از قبل VIP نباشد
        if query.is_vip(vip_id):
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="بازگشت", callback_data="cancel_vip_action", icon_custom_emoji_id="5348027727188344540", style="danger")]
                ]
            )
            return await message.answer(
                f"⚠️ کاربر با آیدی `{vip_id}` قبلاً VIP است!",
                parse_mode="Markdown",
                reply_markup=kb
            )
        
        query.insert_vip_user(vip_id)
        
        # دریافت نام کاربری (اختیاری)
        try:
            user_info = await bot.get_chat(vip_id)
            username = f"@{user_info.username}" if user_info.username else str(vip_id)
        except:
            username = str(vip_id)
        
        await message.answer(
            f"✅ کاربر VIP با آیدی `{vip_id}` اضافه شد!\n"
            f"👤 کاربر: {username}",
            parse_mode="Markdown"
        )
        del waiting_for_vip[user_id]
        return

    # ================= DELETE VIP =================
    if waiting_for_delete_vip.get(user_id):

        if not message.text.isdigit():
            return await message.answer("❌ فقط آیدی عددی بفرست!")

        vip_id = int(message.text)
        
        # بررسی وجود کاربر در دیتابیس
        if not query.user_exists(vip_id):
            return await message.answer(
                f"❌ کاربر با آیدی `{vip_id}` در دیتابیس وجود ندارد!",
                parse_mode="Markdown"
            )
        
        # بررسی اینکه کاربر VIP باشد
        if not query.is_vip(vip_id):
            return await message.answer(
                f"⚠️ کاربر با آیدی `{vip_id}` VIP نیست!",
                parse_mode="Markdown"
            )
        
        # حذف کاربر از VIP
        query.delete_vip_user(vip_id)
        
        # بررسی مجدد اینکه حذف شده باشد
        if query.is_vip(vip_id):
            await message.answer(
                f"❌ خطا در حذف کاربر VIP با آیدی `{vip_id}`!",
                parse_mode="Markdown"
            )
        else:
            # دریافت نام کاربری (اختیاری)
            try:
                user_info = await bot.get_chat(vip_id)
                username = f"@{user_info.username}" if user_info.username else str(vip_id)
            except:
                username = str(vip_id)
            
            await message.answer(
                f"🗑 کاربر VIP با آیدی `{vip_id}` حذف شد!\n"
                f"👤 کاربر: {username}",
                parse_mode="Markdown"
            )
        
        del waiting_for_delete_vip[user_id]
        return
    

    # ================================
# دکمه لغو عملیات VIP
# ================================
@dp.callback_query(F.data == "cancel_vip_action")
async def cancel_vip_action(callback: CallbackQuery):

    user_id = callback.from_user.id

    # پاک کردن حالت انتظار
    waiting_for_vip.pop(user_id, None)
    waiting_for_delete_vip.pop(user_id, None)

    # برگشت به منوی VIP
    vip_users = query.get_vip_users()
    text = "👑 بخش مدیریت کاربران VIP\n\n"

    if vip_users:
        text += "📋 لیست کاربران VIP:\n\n"
        for idx, vip in enumerate(vip_users, 1):
            text += f"{idx}. • `{vip}`\n"
    else:
        text += "⚠️ هیچ کاربر VIP ثبت نشده است."

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن کاربر VIP", callback_data="add_vip", icon_custom_emoji_id="5346004239246183111", style="success")],
            [InlineKeyboardButton(text="حذف کاربر VIP", callback_data="delete_vip", icon_custom_emoji_id="5346176879751612829", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", callback_data="refresh_vip", icon_custom_emoji_id="5346269127059196142", style="primary")]
        ]
    )

    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer("❌ عملیات لغو شد")


# =======================================================
#
#                   درخواست عضویت VIP
#
# =======================================================

@dp.callback_query(F.data == "request_vip")
async def request_vip_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username
    
    # ذخیره درخواست در دیتابیس
    query.add_vip_request(user_id, username)
    
    # دکمه‌های تایید و رد برای ادمین (در کانال)
    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ تایید عضویت VIP", callback_data=f"approve_vip_request_{user_id}", style="success"),
                InlineKeyboardButton(text="❌ رد درخواست", callback_data=f"decline_vip_request_{user_id}", style="danger")
            ]
        ]
    )
    
    # ارسال درخواست به کانال
    caption = (
        f"⭐ **درخواست عضویت VIP**\n\n"
        f"👤 **کاربر:** <code>{user_id}</code>\n"
        f"📝 **نام کاربری:** @{username}\n"
        f"📅 **تاریخ درخواست:** {callback.message.date.strftime('%Y-%m-%d %H:%M')}\n\n"
        f"لطفاً درخواست را بررسی کنید."
    )
    
    try:
        await bot.send_message(
            chat_id=CHANNEL_PAY,
            text=caption,
            reply_markup=admin_kb,
            parse_mode="HTML"
        )
        
        await callback.message.edit_text(
            "✅ **درخواست عضویت VIP شما با موفقیت ارسال شد!**\n\n"
            "🕐 پس از تایید ادمین، می‌توانید از بخش پرداخت کارت به کارت استفاده کنید.\n"
            "🔔 لطفاً صبور باشید، در اسرع وقت بررسی می‌شود.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت به کیف پول", callback_data="back_to_wallet")]
                ]
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"❌ خطا در ارسال درخواست VIP: {e}")
        await callback.message.edit_text(
            "❌ **خطا در ارسال درخواست!**\n\n"
            "لطفاً بعداً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_wallet")]
                ]
            )
        )
    
    await callback.answer()
    

# =========================================
# تایید و رد درخواست VIP توسط ادمین
# =========================================

@dp.callback_query(F.data.startswith("approve_vip_request_"))
async def approve_vip_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[-1])  # گرفتن آخرین قسمت
    username = ""
    try:
            # تلاش برای دریافت نام کاربری از پیام اصلی (اگر در کپشن بود)
            if callback.message.caption:
                import re
                match = re.search(r'نام کاربری: @(\w+)', callback.message.caption)
                if match:
                    username = match.group(1)
    except:
            pass 
    
    # فعال کردن VIP برای کاربر
    query.set_vip(user_id, True)

    ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="درخواست تایید شد", callback_data="none", style="success", disabled=True)],
        ])
    
    # ویرایش پیام در کانال
    await callback.message.edit_text(
        f"✅ **درخواست VIP تایید شد!**\n\n"
        f"👤 کاربر: <code>{user_id}</code>\n"
        f"📝 <b>نام کاربری:</b> @{username}\n\n"
        f"✅ تایید شده توسط: {callback.from_user.full_name}\n"
        f"📅 تاریخ: {callback.message.date.strftime('%Y-%m-%d %H:%M')}",
        reply_markup=ikb,
        parse_mode="HTML"
    )
    
    # اطلاع به کاربر
    try:
        await bot.send_message(
            user_id,
            f"✅ **تبریک! عضویت VIP شما تایید شد!**\n\n"
            f"اکنون می‌توانید از بخش پرداخت کارت به کارت استفاده کنید.\n\n"
            f"از اعتماد شما سپاسگزاریم.",
            parse_mode="HTML"
        )
    except:
        pass
    
    await callback.answer("✅ درخواست VIP تایید شد")


@dp.callback_query(F.data.startswith("decline_vip_request_"))
async def decline_vip_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!", show_alert=True)
    
    user_id = int(callback.data.split("_")[-1])  # گرفتن آخرین قسمت
    username = ""
    try:
            # تلاش برای دریافت نام کاربری از پیام اصلی (اگر در کپشن بود)
            if callback.message.caption:
                import re
                match = re.search(r'نام کاربری: @(\w+)', callback.message.caption)
                if match:
                    username = match.group(1)
    except:
            pass

    ikb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="درخواست رد شد", callback_data="none", style="danger", disabled=True)],
        ])
    
    # ویرایش پیام در کانال
    await callback.message.edit_text(
        f"❌ **درخواست VIP رد شد!**\n\n"
        f"👤 کاربر: <code>{user_id}</code>\n"
        f"📝 <b>نام کاربری:</b> @{username}\n\n"
        f"❌ رد شده توسط: {callback.from_user.full_name}\n"
        f"📅 تاریخ: {callback.message.date.strftime('%Y-%m-%d %H:%M')}",
        reply_markup=ikb,
        parse_mode="HTML"
    )
    
    # اطلاع به کاربر
    try:
        await bot.send_message(
            user_id,
            f"❌ **متاسفانه درخواست VIP شما رد شد!**\n\n"
            f"لطفاً با پشتیبانی تماس بگیرید.",
            parse_mode="HTML"
        )
    except:
        pass
    
    await callback.answer("❌ درخواست VIP رد شد")


# ==========================================================================================================
#
#                               هندلر بخش قیمت‌ها
#
# ==================================================================================================================
# ================================
# دکمه بخش قیمت ها
# ================================
@dp.message(F.text == "بخش قیمت ها")
async def price_section_start(message: Message):

    if not is_admin(message.from_user.id):
        return await message.answer(
            "❌ شما به این بخش دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="tuunel سرور تانل",icon_custom_emoji_id="5346024644635804737", callback_data="price_panel_1", style="primary")],
        ]
    )
    
    await message.answer(
        "🏷 **مدیریت قیمت اشتراک‌ها**\n\n"
        "لطفاً پنل مورد نظر را انتخاب کنید:",
        reply_markup=kb,
        parse_mode="Markdown"
    )



@dp.callback_query(F.data == "price_panel_1")
async def price_panel_1_callback(callback: CallbackQuery):


    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=" بخش قیمت یوزر عادی",icon_custom_emoji_id="5346024644635804737", callback_data="price_panel1_users", style="success")],
            [InlineKeyboardButton(text="بخش قیمت همکار", icon_custom_emoji_id="5348392971207194994",callback_data="price_panel1_partner", style="primary" )],
])
    await callback.message.edit_text(
        "🏷 **مدیریت قیمت اشتراک‌ها**\n\n"
        "لطفاً پنل مورد نظر را انتخاب کنید:",
        reply_markup=kb,
        parse_mode="Markdown"
    )


# ================================
# نمایش قیمت‌های پنل 1 (کال‌بک)
# ================================
@dp.callback_query(F.data == "price_panel1_users")
async def price_panel_1_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    # فراخوانی تابع با callback (نه callback.message)
    await show_panel1_prices(callback)
    await callback.answer()

# ================================
# نمایش قیمت‌های پنل 2 (کال‌بک)
# ================================
@dp.callback_query(F.data == "price_panel2_users")
async def price_panel_2_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    await show_panel2_prices(callback)
    await callback.answer()




# ================================
# نمایش قیمت‌های پنل 1 برای کاربر عادی
# ================================
async def show_panel1_prices(target):
    """نمایش قیمت‌های پنل 1 برای کاربران عادی"""
    panel = 1
    user_type = 'normal'
    sizes = ['1GIG', '10GIG', '30GIG', '60GIG', '100GIG', '200GIG']
    size_names = ['1 گیگ', '10 گیگ', '30 گیگ', '60 گیگ', '100 گیگ', '200 گیگ']
    
    # دریافت قیمت‌ها
    prices = {}
    for size in sizes:
        price = query.get_price(panel, size, user_type)
        prices[size] = price
    
    text = f"🏷 **مدیریت قیمت - پنل {panel} (تانل نت ملی)**\n\n"
    text += f"👥 **نوع کاربر: کاربران عادی**\n\n"
    for i, size in enumerate(sizes):
        price = prices[size]
        if price == 0:
            text += f"• {size_names[i]}: رایگان\n"
        else:
            text += f"• {size_names[i]}: {price:,} تومان\n"
    
    text += "\n📝 برای تغییر قیمت کلیک کنید:"
    
    buttons = []
    row1 = []
    for i in range(3):
        size = sizes[i]
        name = size_names[i]
        # ✅ فرمت صحیح: edit_price_1_1GIG_normal
        row1.append(InlineKeyboardButton(text=f"✏️ {name}", callback_data=f"edit_price_{panel}_{size}_normal"))
    buttons.append(row1)
    
    row2 = []
    for i in range(3, 6):
        size = sizes[i]
        name = size_names[i]
        row2.append(InlineKeyboardButton(text=f"✏️ {name}", callback_data=f"edit_price_{panel}_{size}_normal"))
    buttons.append(row2)
    
    buttons.append([InlineKeyboardButton(text="بازگشت", callback_data="back_to_price_panel1_menu", icon_custom_emoji_id="5348027727188344540", style="danger")])
    
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    try:
        await target.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await target.answer("ℹ️ قیمت‌ها قبلاً به‌روز هستند", show_alert=False)
        else:
            raise


# ================================
# نمایش قیمت‌های پنل 1 برای همکار
# ================================
async def show_panel1_prices_partner(target):
    """نمایش قیمت‌های پنل 1 برای همکاران"""
    panel = 1
    user_type = 'partner'
    sizes = ['1GIG', '10GIG', '30GIG', '60GIG', '100GIG', '200GIG']
    size_names = ['1 گیگ', '10 گیگ', '30 گیگ', '60 گیگ', '100 گیگ', '200 گیگ']
    
    # دریافت قیمت‌ها
    prices = {}
    for size in sizes:
        price = query.get_price(panel, size, user_type)
        prices[size] = price
    
    text = f"🏷 **مدیریت قیمت - پنل {panel} (تانل نت ملی)**\n\n"
    text += f"👥 **نوع کاربر: همکاران**\n\n"
    for i, size in enumerate(sizes):
        price = prices[size]
        if price == 0:
            text += f"• {size_names[i]}: رایگان\n"
        else:
            text += f"• {size_names[i]}: {price:,} تومان\n"
    
    text += "\n📝 برای تغییر قیمت کلیک کنید:"
    
    buttons = []
    row1 = []
    for i in range(3):
        size = sizes[i]
        name = size_names[i]
        # ✅ فرمت صحیح: edit_price_1_1GIG_partner
        row1.append(InlineKeyboardButton(text=f"✏️ {name}", callback_data=f"edit_price_{panel}_{size}_partner"))
    buttons.append(row1)
    
    row2 = []
    for i in range(3, 6):
        size = sizes[i]
        name = size_names[i]
        row2.append(InlineKeyboardButton(text=f"✏️ {name}", callback_data=f"edit_price_{panel}_{size}_partner"))
    buttons.append(row2)
    
    buttons.append([InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_to_price_panel1_menu", style="danger")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    try:
        await target.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await target.answer("ℹ️ قیمت‌ها قبلاً به‌روز هستند", show_alert=False)
        else:
            raise


# ================================
# تغییر قیمت کاربر عادی
# ================================
@dp.callback_query(F.data.startswith("edit_price_") & F.data.endswith("_normal"))
async def edit_price_normal_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    # فرمت: edit_price_1_1GIG_normal
    parts = callback.data.split("_")
    
    # ✅ بررسی صحیح تعداد parts
    if len(parts) < 4:
        return await callback.answer("❌ خطا در فرمت داده!", show_alert=True)
    
    try:
        panel = int(parts[2])
        size = parts[3]
        user_type = 'normal'
    except (IndexError, ValueError) as e:
        print(f"Error parsing: {parts}, error: {e}")
        return await callback.answer("❌ خطا در فرمت داده!", show_alert=True)
    
    size_names = {
        '1GIG': '1 گیگ',
        '10GIG': '10 گیگ',
        '30GIG': '30 گیگ',
        '60GIG': '60 گیگ',
        '100GIG': '100 گیگ',
        '200GIG': '200 گیگ'
    }
    
    # ذخیره وضعیت برای دریافت قیمت جدید
    waiting_for_price[callback.from_user.id] = {
        "panel": panel,
        "size": size,
        "user_type": user_type,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id
    }
    
    current_price = query.get_price(panel, size, user_type)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_price_action", style="danger")]
        ]
    )
    
    text = (
        f"✏️ **تغییر قیمت کاربر عادی - {size_names[size]} - پنل {panel}**\n\n"
        f"💰 قیمت فعلی: {current_price:,} تومان\n\n"
        f"لطفاً قیمت جدید را به صورت عدد (بدون کاما) وارد کنید:\n\n"
        f"▶ **مثال:** `50000`"
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()


# ================================
# تغییر قیمت همکار
# ================================
@dp.callback_query(F.data.startswith("edit_price_") & F.data.endswith("_partner"))
async def edit_price_partner_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    # فرمت: edit_price_1_1GIG_partner
    parts = callback.data.split("_")
    
    # ✅ بررسی صحیح تعداد parts
    if len(parts) < 4:
        return await callback.answer("❌ خطا در فرمت داده!", show_alert=True)
    
    try:
        panel = int(parts[2])
        size = parts[3]
        user_type = 'partner'
    except (IndexError, ValueError) as e:
        print(f"Error parsing: {parts}, error: {e}")
        return await callback.answer("❌ خطا در فرمت داده!", show_alert=True)
    
    size_names = {
        '1GIG': '1 گیگ',
        '10GIG': '10 گیگ',
        '30GIG': '30 گیگ',
        '60GIG': '60 گیگ',
        '100GIG': '100 گیگ',
        '200GIG': '200 گیگ'
    }
    
    # ذخیره وضعیت برای دریافت قیمت جدید
    waiting_for_price[callback.from_user.id] = {
        "panel": panel,
        "size": size,
        "user_type": user_type,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id
    }
    
    current_price = query.get_price(panel, size, user_type)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="cancel_price_action", style="danger")]
        ]
    )
    
    text = (
        f"✏️ **تغییر قیمت همکار - {size_names[size]} - پنل {panel}**\n\n"
        f"💰 قیمت فعلی: {current_price:,} تومان\n\n"
        f"لطفاً قیمت جدید را به صورت عدد (بدون کاما) وارد کنید:\n\n"
        f"▶ **مثال:** `50000`"
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()


# ================================
# کال‌بک قیمت کاربر عادی
# ================================
@dp.callback_query(F.data == "price_panel1_users")
async def price_panel_1_users_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    try:
        await callback.message.edit_text(
            "⏳ در حال بارگذاری...",
            parse_mode="Markdown"
        )
    except:
        pass
    
    await show_panel1_prices(callback)
    await callback.answer()


# ================================
# کال‌بک قیمت همکار
# ================================
@dp.callback_query(F.data == "price_panel1_partner")
async def price_panel_1_partner_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    try:
        await callback.message.edit_text(
            "⏳ در حال بارگذاری...",
            parse_mode="Markdown"
        )
    except:
        pass
    
    await show_panel1_prices_partner(callback)
    await callback.answer()


# ================================
# تابع کمکی برای نمایش قیمت‌های پنل 2
# ================================
async def show_panel2_prices(target):
    """نمایش قیمت‌های پنل 2 - هم برای Message و هم برای Callback"""
    panel = 2
    sizes = ['1GIG', '10GIG', '30GIG', '60GIG', '100GIG', '200GIG']
    size_names = ['1 گیگ', '10 گیگ', '30 گیگ', '60 گیگ', '100 گیگ', '200 گیگ']
    
    # دریافت قیمت‌ها
    prices = {}
    for size in sizes:
        price = query.get_price(panel, size)
        prices[size] = price
    
    # متن کوتاه شده
    text = f"🏷 **مدیریت قیمت - پنل {panel} (استارلینک)**\n\n"
    for i, size in enumerate(sizes):
        price = prices[size]
        text += f"• {size_names[i]}: {price:,} تومان\n"
    
    text += "\n📝 برای تغییر قیمت کلیک کنید:"
    
    # دکمه‌های تغییر قیمت
    buttons = []
    for i, size in enumerate(sizes):
        buttons.append([InlineKeyboardButton(
            text=f"✏️ {size_names[i]}",
            callback_data=f"edit_price_{panel}_{size}"
        )])
    
    buttons.append([InlineKeyboardButton(text="🔙 بازگشت", callback_data="price_panel_2", style="danger")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    try:
        if hasattr(target, 'edit_text'):
            await target.edit_text(text, reply_markup=kb, parse_mode="Markdown")
        else:
            await target.answer(text, reply_markup=kb, parse_mode="Markdown")
    except TelegramBadRequest as e:
        if "MESSAGE_TOO_LONG" in str(e):
            simple_text = f"🏷 **پنل {panel}**\n\n"
            for i, size in enumerate(sizes):
                price = prices[size]
                simple_text += f"{i+1}. {size_names[i]}: {price:,} تومان\n"
            
            if hasattr(target, 'edit_text'):
                await target.edit_text(simple_text, reply_markup=kb, parse_mode="Markdown")
            else:
                await target.answer(simple_text, reply_markup=kb, parse_mode="Markdown")






@dp.message(lambda m: waiting_for_price.get(m.from_user.id))
async def handle_new_price(message: Message):
    user_id = message.from_user.id
    
    data = waiting_for_price.get(user_id)
    if not data:
        return
    
    price_text = message.text.strip()
    price_text = price_text.replace(",", "").replace(" ", "")
    
    if not price_text.isdigit():
        await message.answer(
            "❌ **خطا:** لطفاً فقط عدد انگلیسی وارد کنید!\n\n"
            "مثال: `50000`",
            parse_mode="Markdown"
        )
        return
    
    new_price = int(price_text)
    
    panel = data["panel"]
    size = data["size"]
    user_type = data.get("user_type", "normal")
    message_id = data.get("message_id")
    chat_id = data.get("chat_id")
    
    # ذخیره قیمت جدید
    query.set_price(panel, size, new_price, user_type)
    
    size_names = {
        '1GIG': '1 گیگ',
        '10GIG': '10 گیگ',
        '30GIG': '30 گیگ',
        '60GIG': '60 گیگ',
        '100GIG': '100 گیگ',
        '200GIG': '200 گیگ'
    }
    
    user_type_text = "همکاران" if user_type == "partner" else "کاربران عادی"
    
    back_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بازگشت به منوی قیمت‌ها", callback_data=f"back_to_panel_{panel}_{user_type}", icon_custom_emoji_id="5348027727188344540", style="danger")]
        ]
    )
    
    try:
        await bot.edit_message_text(
            f"✅ **قیمت با موفقیت تغییر کرد!**\n\n"
            f"📦 پنل {panel} - {size_names[size]}\n"
            f"👥 نوع کاربر: {user_type_text}\n"
            f"💰 قیمت جدید: {new_price:,} تومان",
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=back_kb,
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"خطا در ویرایش: {e}")
        await message.answer(
            f"✅ **قیمت با موفقیت تغییر کرد!**\n\n"
            f"📦 پنل {panel} - {size_names[size]}\n"
            f"👥 نوع کاربر: {user_type_text}\n"
            f"💰 قیمت جدید: {new_price:,} تومان",
            reply_markup=back_kb,
            parse_mode="Markdown"
        )
    
    waiting_for_price.pop(user_id, None)
    
    try:
        await message.delete()
    except:
        pass


# ================================
# لغو عملیات تغییر قیمت
# ================================
@dp.callback_query(F.data == "cancel_price_action")
async def cancel_price_action(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    waiting_for_price.pop(user_id, None)
    
    back_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 بازگشت به بخش قیمت‌ها", callback_data="back_to_panel_", style="primary")]
        ]
    )
    
    await callback.message.edit_text(
        "❌ عملیات تغییر قیمت لغو شد.",
        reply_markup=back_kb,
        parse_mode="Markdown"
    )
    await callback.answer()


# ================================
# بازگشت به منوی قیمت پنل
# ================================
@dp.callback_query(F.data.startswith("back_to_panel_"))
async def back_to_panel_prices(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    # دیباگ: چاپ کنید ببینید دقیقاً چه چیزی می‌آید
    print(f"back_to_panel_ callback.data: {callback.data}")
    
    parts = callback.data.split("_")
    print(f"parts: {parts}")
    
    # فرمت‌های احتمالی:
    # "back_to_panel_1_normal" -> parts = ['back', 'to', 'panel', '1', 'normal']
    # "back_to_panel_1_partner" -> parts = ['back', 'to', 'panel', '1', 'partner']
    # "back_to_panel_1" -> parts = ['back', 'to', 'panel', '1'] (بدون user_type)
    
    try:
        if len(parts) >= 4:
            panel = int(parts[3])
            user_type = parts[4] if len(parts) > 4 else "normal"
        else:
            # فرمت پیش‌فرض
            panel = 1
            user_type = "normal"
    except (IndexError, ValueError) as e:
        print(f"Error parsing back_to_panel: {e}")
        panel = 1
        user_type = "normal"
    
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except:
        pass
    
    # نمایش منوی مناسب بر اساس پنل و نوع کاربر
    if panel == 1:
        if user_type == "partner":
            await show_panel1_prices_partner(callback)
        else:
            await show_panel1_prices(callback)
    else:
        await show_panel2_prices(callback)
    
    await callback.answer()

# ================================
# بازگشت به منوی اصلی قیمت‌ها
# ================================
# ================================
# بازگشت به منوی انتخاب نوع قیمت
# ================================
@dp.callback_query(F.data == "back_to_price_panel1_menu")
async def back_to_price_panel1_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی ندارید!", show_alert=True)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=" بخش قیمت یوزر عادی", icon_custom_emoji_id="5346024644635804737", callback_data="price_panel1_users", style="success")],
            [InlineKeyboardButton(text="بخش قیمت همکار", icon_custom_emoji_id="5348392971207194994", callback_data="price_panel1_partner", style="primary")],
        ]
    )
    
    await callback.message.edit_text(
        "🏷 **مدیریت قیمت اشتراک‌ها**\n\n"
        "لطفاً نوع کاربر را انتخاب کنید:",
        reply_markup=kb,
        parse_mode="Markdown"
    )
    await callback.answer()





# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
@dp.callback_query(F.data == "back_to_management")
async def back_to_management(callback: CallbackQuery):
    # برگشت به منوی مدیریت
    user_id = callback.from_user.id
    has_manager_access = is_manager(user_id)
    
    admin_kb = []
    admin_kb.append([KeyboardButton(text="آمار ربات", icon_custom_emoji_id="5345901121376371010", style="Primary")])
    
    if has_manager_access:
        admin_kb.append([
            KeyboardButton(text="بخش ادمین ها", icon_custom_emoji_id="5346136537123801643"),
            KeyboardButton(text="بخش VIP ها", icon_custom_emoji_id="5346267671065281783")
        ])
    
    admin_kb.append([
            KeyboardButton(text="بخش اشتراک ها", icon_custom_emoji_id="5346267671065281783"),
            KeyboardButton(text="بخش قیمت ها", icon_custom_emoji_id="5348392971207194994")
        ])
    admin_kb.append([KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")])
    
    admin_kb_markup = ReplyKeyboardMarkup(keyboard=admin_kb, resize_keyboard=True)
    
    await callback.message.answer(
        "ادمین گرامی به پنل مدیریت خوش آمدید، "
        "برای انجام عملیات مورد نظر یکی از دکمه های منو را انتخاب کنید.",
        reply_markup=admin_kb_markup
    )
    await callback.answer()


@dp.message(F.text == "بازگشت به منوی اصلی")
async def go_to_main_menu(message: Message):

    kb = get_main_keyboard(message.from_user.id)

    await message.answer("به منوی اصلی خوش امدید",
    reply_markup=kb
    )
######
# =====================================================================================================================
#
# 
#                                                    callback
#
#
# ======================================================================================================================


# ================================
#           callback مدیریت
# ================================
@dp.callback_query(F.data == "faq_support")
async def faq_support_handler(callback: CallbackQuery):
    await callback.message.answer(
        p("به بخش سوالات رایج {p_emoji1} خوش آمدید\n\n\n"
        "1. این سرویس برای ترید پیشنهاد نمی‌شود.\n"
        "2. اگر سرویس وصل نشد، عکس خطا را برای پشتیبانی بفرستید.\n"
        "3. اگر مشکل از سمت ما حل نشود، درخواست بازگشت وجه بررسی می‌شود.\n\n\n"
        "اگر جواب سوالتان را پیدا نکردید، به پشتیبانی پیام بدهید."
        ),
        parse_mode="HTML"
        
        )
    await callback.answer()  # خیلی مهم!
#####   
# ================================
# دکمه افزودن ادمین
# ================================
@dp.callback_query(F.data == "add_admin")
async def add_admin_handler(callback: CallbackQuery):

    if not is_manager(callback.from_user.id):
        return await callback.message.answer(
            "❌ شما به بخش ادمین ها دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

    waiting_for_admin[callback.from_user.id] = True
    await callback.message.answer("📥 لطفا آیدی عددی کاربر رو ارسال کن:")

# ================================
# دکمه حذف ادمین
# ================================
@dp.callback_query(F.data == "delete_admin")
async def remove_admin_start(callback: CallbackQuery):

    if not is_manager(callback.from_user.id):
        return await callback.message.answer("❌ دسترسی نداری")

    waiting_for_delete_admin[callback.from_user.id] = True
    

    await callback.message.answer("📥 آیدی ادمینی که می‌خوای حذف کنی رو ارسال کن:")
# ================================
# رفریش لیست ادمین‌ها
# ================================
@dp.callback_query(F.data == "refresh_admins")
async def refresh_admins(callback: CallbackQuery):
    if not is_manager(callback.from_user.id):
        return await callback.answer("❌ دسترسی نداری")

    admins = query.get_admin()

    text = "👮‍♂️ بخش مدیریت ادمین‌ها\n\n"

    if admins:
        text += "📋 لیست ادمین‌ها:\n\n"
        for admin in admins:
            text += f"• `{admin}`\n"
    else:
        text += "⚠️ هیچ ادمینی ثبت نشده است."

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن ادمین", icon_custom_emoji_id="5346004239246183111",  callback_data="add_admin", style="success")],
            [InlineKeyboardButton(text="حذف ادمین", icon_custom_emoji_id="5346176879751612829", callback_data="delete_admin", style="danger")],
            [InlineKeyboardButton(text="بروزرسانی لیست", icon_custom_emoji_id="5346269127059196142",  callback_data="refresh_admins", style="primary")]
        ]
    )

    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("🔄 لیست از قبل به‌روز بود")
        else:
            raise

    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
        await callback.answer("✅ لیست بروزرسانی شد")
    except TelegramBadRequest:
        await callback.answer("🔄 بدون تغییر")
# ================================
# دکمه های بخش مدیریت ادمین‌ها
# ================================
@dp.message(lambda m: waiting_for_admin.get(m.from_user.id) or waiting_for_delete_admin.get(m.from_user.id))
async def handle_admin_id(message: Message):

    user_id = message.from_user.id
    # ================= ADD ADMIN =================
    if waiting_for_admin.get(user_id):

        if not message.text.isdigit():

            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="بازگشت", callback_data="cancel_admin_action",icon_custom_emoji_id="5348027727188344540", style="danger")]
        ]
    )
            
            return await message.answer("❌ فقط آیدی عددی بفرست!", reply_markup=kb)

        admin_id = int(message.text)
        query.insert_admin(admin_id)

        await message.answer(f"✅ ادمین اضافه شد: {admin_id}")

        del waiting_for_admin[user_id]
        return

    # ================= DELETE ADMIN =================
    if waiting_for_delete_admin.get(user_id):

        if not message.text.isdigit():
            return await message.answer("❌ فقط آیدی عددی بفرست!")

        admin_id = int(message.text)

        query.delete_admin(admin_id)

        await message.answer(f"🗑 ادمین حذف شد: {admin_id}")

        del waiting_for_delete_admin[user_id]
        return
    




# ================================
# دکمه افزودن اشتراک
# ================================
# ================================
# دکمه افزودن اشتراک
# ================================
@dp.callback_query(F.data == "add_sub")
async def add_sub_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.message.answer(
            "❌ شما به مدیریت دسترسی ندارید.\n"
            "در صورت نیاز به سطح دسترسی بالاتر، با ادمین اصلی تماس بگیرید."
        )

    # دریافت تعداد اشتراک‌های هر حجم
    sub_1gig = query.get_sub_1gig()
    sub_10gig = query.get_sub_10gig()
    sub_30gig = query.get_sub_30gig()
    sub_60gig = query.get_sub_60gig()
    sub_100gig = query.get_sub_100gig()
    sub_200gig = query.get_sub_200gig()
    
    count_1gig = len(sub_1gig) if sub_1gig else 0
    count_10gig = len(sub_10gig) if sub_10gig else 0
    count_30gig = len(sub_30gig) if sub_30gig else 0
    count_60gig = len(sub_60gig) if sub_60gig else 0
    count_100gig = len(sub_100gig) if sub_100gig else 0
    count_200gig = len(sub_200gig) if sub_200gig else 0

    # ساخت کیبورد با نمایش تعداد لینک‌ها
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"1 گیگ ({count_1gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_1gig")],
            [InlineKeyboardButton(text=f"10 گیگ ({count_10gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_10gig")],
            [InlineKeyboardButton(text=f"30 گیگ ({count_30gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_30gig")],
            [InlineKeyboardButton(text=f"60 گیگ ({count_60gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_60gig")],
            [InlineKeyboardButton(text=f"100 گیگ ({count_100gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_100gig")],
            [InlineKeyboardButton(text=f"200 گیگ ({count_200gig})", icon_custom_emoji_id="5346267671065281783", callback_data="sub_type_200gig")],
            [InlineKeyboardButton(text=" بازگشت", icon_custom_emoji_id="5348027727188344540", callback_data="cancel_sub_action", style="danger")]
        ]
    )
    
    await callback.message.edit_text(p("{p_emoji20} لطفا حجم اشتراک مورد نظر برای افزودن را انتخاب کنید:"), reply_markup=kb, parse_mode="HTML")
    await callback.answer()

# ================================
# انتخاب نوع اشتراک برای افزودن
# ================================
@dp.callback_query(F.data.startswith("sub_type_"))
async def select_sub_type(callback: CallbackQuery):
    # استخراج حجم اشتراک
    sub_size = callback.data.replace("sub_type_", "")  # مثلاً "1gig"
    
    # ذخیره در دیکشنری با مرحله اول
    waiting_for_sub[callback.from_user.id] = {
        "size": sub_size,
        "step": "waiting_for_link"
    }
    
    await callback.message.answer(
        f"✅ حجم {sub_size.replace('gig', ' گیگ')} انتخاب شد.\n\n"
        f"📥 لطفا لینک ساب رو ارسال کنید:"
    )
    await callback.answer()

# ================================
# دکمه حذف اشتراک
# ================================
# ================================
# دکمه حذف اشتراک
# ================================
@dp.callback_query(F.data == "delete_sub")
async def delete_sub_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.message.answer("❌ دسترسی نداری")
    
    # دریافت تعداد اشتراک‌های هر حجم
    sub_1gig = query.get_sub_1gig()
    sub_10gig = query.get_sub_10gig()
    sub_30gig = query.get_sub_30gig()
    sub_60gig = query.get_sub_60gig()
    sub_100gig = query.get_sub_100gig()
    sub_200gig = query.get_sub_200gig()
    
    count_1gig = len(sub_1gig) if sub_1gig else 0
    count_10gig = len(sub_10gig) if sub_10gig else 0
    count_30gig = len(sub_30gig) if sub_30gig else 0
    count_60gig = len(sub_60gig) if sub_60gig else 0
    count_100gig = len(sub_100gig) if sub_100gig else 0
    count_200gig = len(sub_200gig) if sub_200gig else 0
    
    # انتخاب حجم اشتراک برای حذف
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"1 گیگ ({count_1gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_1gig")],
            [InlineKeyboardButton(text=f"10 گیگ ({count_10gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_10gig")],
            [InlineKeyboardButton(text=f"30 گیگ ({count_30gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_30gig")],
            [InlineKeyboardButton(text=f"60 گیگ ({count_60gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_60gig")],
            [InlineKeyboardButton(text=f"100 گیگ ({count_100gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_100gig")],
            [InlineKeyboardButton(text=f"200 گیگ ({count_200gig})", icon_custom_emoji_id="5346267671065281783", callback_data="del_sub_type_200gig")],
            [InlineKeyboardButton(text=" بازگشت", icon_custom_emoji_id="5348027727188344540", callback_data="cancel_sub_action", style="danger")]
        ]
    )
    
    await callback.message.edit_text(p("{p_emoji20} لطفا حجم اشتراک مورد نظر برای حذف را انتخاب کنید:"), reply_markup=kb, parse_mode="HTML")
    await callback.answer()

# ================================
# انتخاب نوع اشتراک برای حذف
# ================================
@dp.callback_query(F.data.startswith("del_sub_type_"))
async def select_delete_sub_type(callback: CallbackQuery):
    sub_size = callback.data.replace("del_sub_type_", "")
    
    waiting_for_delete_sub[callback.from_user.id] = {
        "size": sub_size,
        "step": "waiting_for_link"
    }
    
    await callback.message.answer(
        f"📥 لطفا لینک ساب اشتراک {sub_size.replace('gig', ' گیگ')} را که می‌خواهید حذف کنید، ارسال نمایید:"
    )
    await callback.answer()

# ================================
# هندلر اصلی برای دریافت لینک ساب و کانفیگ
# ================================
@dp.message(lambda m: waiting_for_sub.get(m.from_user.id) or waiting_for_delete_sub.get(m.from_user.id))
async def handle_sub_info(message: Message):
    user_id = message.from_user.id
    
    # ================= افزودن اشتراک =================
    if user_id in waiting_for_sub:
        sub_data = waiting_for_sub[user_id]
        
        # مرحله 1: دریافت لینک ساب
        if sub_data["step"] == "waiting_for_link":
            sub_link = message.text.strip()
            
            # اعتبارسنجی لینک ساب با تابع validate_sub_link
            if not validate_sub_link(sub_link):
                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_sub_action", style="danger")]
                    ]
                )
                # در هندلر handle_sub_info، پیام خطا را به این شکل تغییر دهید:
                return await message.answer(
                    "❌ **لینک ساب نامعتبر!**\n\n"
                    "لینک ساب باید:\n"
                    "✅ با `http://` یا `https://` شروع شود\n"
                    "✅ یک آدرس معتبر باشد\n\n"
                    "**مثال صحیح:**\n"
                    "`https://example.com/subscription/abc123`\n"
                    "`http://myserver.com/sub`\n\n"
                    "لطفا مجدداً ارسال کنید:",
                     reply_markup=kb,
                     parse_mode="Markdown"
)
            
            # ذخیره لینک ساب و رفتن به مرحله بعد
            sub_data["sub_link"] = sub_link
            sub_data["step"] = "waiting_for_config"
            waiting_for_sub[user_id] = sub_data
            
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_sub_action", style="danger")]
                ]
            )
            
            await message.answer(
                "✅ لینک ساب معتبر ذخیره شد.\n\n"
                "📥 حالا لینک کانفیگ vless رو ارسال کنید:\n\n"
                "⚠️ توجه: کانفیگ باید با vless:// شروع شود",
                reply_markup=kb
            )
            return
        
        # مرحله 2: دریافت کانفیگ vless
        if sub_data["step"] == "waiting_for_config":
            vless_config = message.text.strip()
            
            # اعتبارسنجی کانفیگ vless با تابع validate_vless_config
            if not validate_vless_config(vless_config):
                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_sub_action", style="danger")]
                    ]
                )
                return await message.answer(
                    "❌ **کانفیگ vless نامعتبر!**\n\n"
                    "کانفیگ باید:\n"
                    "✅ با `vless://` شروع شود\n"
                    "✅ شامل `@` باشد (آدرس سرور)\n\n"
                    "**مثال صحیح:**\n"
                    "`vless://uuid@server.com:443?params#name`\n\n"
                    "لطفا مجدداً ارسال کنید:",
                    reply_markup=kb,
                    parse_mode="Markdown"
                )
            
            sub_link = sub_data["sub_link"]
            sub_size = sub_data["size"]
            
            # ذخیره در دیتابیس بر اساس حجم اشتراک
            try:
                if sub_size == "1gig":
                    query.insert_sub_1gig(sub_link, vless_config)
                elif sub_size == "10gig":
                    query.insert_sub_10gig(sub_link, vless_config)
                elif sub_size == "30gig":
                    query.insert_sub_30gig(sub_link, vless_config)
                elif sub_size == "60gig":
                    query.insert_sub_60gig(sub_link, vless_config)
                elif sub_size == "100gig":
                    query.insert_sub_100gig(sub_link, vless_config)
                elif sub_size == "200gig":
                    query.insert_sub_200gig(sub_link, vless_config)
                else:
                    await message.answer("❌ حجم اشتراک نامعتبر است!")
                    del waiting_for_sub[user_id]
                    return
                
                # پاک کردن وضعیت
                del waiting_for_sub[user_id]

                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="افزودن اشتراک تست",icon_custom_emoji_id="5406756500108501710", style="success" , callback_data="add_test_sub")],
                        [InlineKeyboardButton(text="افزودن اشتراک", icon_custom_emoji_id="5346004239246183111", style="success", callback_data="add_sub")],
                        [InlineKeyboardButton(text="حذف اشتراک", icon_custom_emoji_id="5346176879751612829", style="danger", callback_data="delete_sub")],
                        [InlineKeyboardButton(text="دیدن لیست", icon_custom_emoji_id="5346269127059196142", style="primary", callback_data="refresh_sub")]
        ]
    )
                
                # نمایش نتیجه
                size_text = sub_size.replace("gig", " گیگ")
                await message.answer(
                    f"✅ اشتراک {size_text} با موفقیت اضافه شد!\n\n"
                    f"🔗 لینک ساب:\n<code>{sub_link}</code>\n\n"
                    f"⚙️ کانفیگ vless:\n<code>{vless_config}</code>",
                    reply_markup=kb,
                    parse_mode="HTML"
                )
                
            except Exception as e:
                await message.answer(f"❌ خطا در ذخیره سازی: {str(e)}")
                del waiting_for_sub[user_id]
            
            return
    
    # ================= حذف اشتراک =================
    if user_id in waiting_for_delete_sub:
        sub_data = waiting_for_delete_sub[user_id]
        
        if sub_data["step"] == "waiting_for_link":
            sub_link = message.text.strip()
            
            # اعتبارسنجی لینک ساب برای حذف
            if not validate_sub_link(sub_link):
                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="❌ انصراف", callback_data="cancel_sub_action", style="danger")]
                    ]
                )
                return await message.answer(
                    "❌ **لینک ساب نامعتبر!**\n\n"
                    "لینک ساب باید حاوی کلمه 'sub' باشد.\n"
                    "لطفا مجدداً لینک ساب معتبر ارسال کنید:",
                    reply_markup=kb,
                    parse_mode="Markdown"
                )
            
            sub_size = sub_data["size"]
            
            # حذف از دیتابیس بر اساس حجم اشتراک
            try:
                if sub_size == "1gig":
                    query.delete_sub_1gig(sub_link)
                elif sub_size == "10gig":
                    query.delete_sub_10gig(sub_link)
                elif sub_size == "30gig":
                    query.delete_sub_30gig(sub_link)
                elif sub_size == "60gig":
                    query.delete_sub_60gig(sub_link)
                elif sub_size == "100gig":
                    query.delete_sub_100gig(sub_link)
                elif sub_size == "200gig":
                    query.delete_sub_200gig(sub_link)
                else:
                    await message.answer("❌ حجم اشتراک نامعتبر است!")
                    del waiting_for_delete_sub[user_id]
                    return
                
                # پاک کردن وضعیت
                del waiting_for_delete_sub[user_id]

                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="افزودن اشتراک تست",icon_custom_emoji_id="5406756500108501710", style="success" , callback_data="add_test_sub")],
                        [InlineKeyboardButton(text="افزودن اشتراک", icon_custom_emoji_id="5346004239246183111", style="success", callback_data="add_sub")],
                        [InlineKeyboardButton(text="حذف اشتراک", icon_custom_emoji_id="5346176879751612829", style="danger", callback_data="delete_sub")],
                        [InlineKeyboardButton(text="دیدن لیست", icon_custom_emoji_id="5346269127059196142", style="primary", callback_data="refresh_sub")]
        ]
    )
                
                size_text = sub_size.replace("gig", " گیگ")
                await message.answer(
                    f"✅ اشتراک {size_text} با موفقیت حذف شد!\n\n"
                    f"🔗 لینک ساب حذف شده:\n<code>{sub_link}</code>",
                    reply_markup=kb,
                    parse_mode="HTML"
                )
                
            except Exception as e:
                await message.answer(f"❌ خطا در حذف: {str(e)}")
                del waiting_for_delete_sub[user_id]
            
            return

# ================================
# دکمه انصراف از عملیات اشتراک
# ================================
@dp.callback_query(F.data == "cancel_sub_action")
async def cancel_sub_action(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # پاک کردن وضعیت‌های انتظار
    waiting_for_sub.pop(user_id, None)
    waiting_for_delete_sub.pop(user_id, None)
    
    await callback.message.edit_text("❌ عملیات افزودن/حذف اشتراک لغو شد.")
    await callback.answer()

# ================================
# رفریش لیست اشتراک ها
# ================================
@dp.callback_query(F.data == "refresh_sub")
async def refresh_sub(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ دسترسی نداری", show_alert=True)

    sub_1gig = query.get_sub_1gig()
    sub_10gig = query.get_sub_10gig()
    sub_30gig = query.get_sub_30gig()
    sub_60gig = query.get_sub_60gig()
    sub_100gig = query.get_sub_100gig()
    sub_200gig = query.get_sub_200gig()
    test_subs = query.get_test_subscriptions_count()
    
    text = "👮‍♂️ **بخش مدیریت اشتراک ها**\n\n"
    
    text += f"🎁 <b>اشتراک تست:</b> {test_subs} عدد\n"
    text += f"📦 <b>1 گیگ:</b> {len(sub_1gig) if sub_1gig else 0} عدد\n"
    text += f"📦 <b>10 گیگ:</b> {len(sub_10gig) if sub_10gig else 0} عدد\n"
    text += f"📦 <b>30 گیگ:</b> {len(sub_30gig) if sub_30gig else 0} عدد\n"
    text += f"📦 <b>60 گیگ:</b> {len(sub_60gig) if sub_60gig else 0} عدد\n"
    text += f"📦 <b>100 گیگ:</b> {len(sub_100gig) if sub_100gig else 0} عدد\n"
    text += f"📦 <b>200 گیگ:</b> {len(sub_200gig) if sub_200gig else 0} عدد\n"

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="افزودن اشتراک تست",icon_custom_emoji_id="5406756500108501710", style="success" , callback_data="add_test_sub")],
            [InlineKeyboardButton(text="افزودن اشتراک", icon_custom_emoji_id="5346004239246183111", style="success", callback_data="add_sub")],
            [InlineKeyboardButton(text="حذف اشتراک", icon_custom_emoji_id="5346176879751612829", style="danger", callback_data="delete_sub")],
            [InlineKeyboardButton(text="دیدن لیست", icon_custom_emoji_id="5346269127059196142", style="primary", callback_data="refresh_sub")]
        ]
    )

    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("🔄 لیست از قبل به‌روز بود")
        else:
            raise

    await callback.answer("✅ لیست بروزرسانی شد")

# =================
# cancel admin action
# =================
@dp.callback_query(F.data == "cancel_admin_action")
async def cancel_admin_action(callback: CallbackQuery):
    user_id = callback.from_user.id

    # پاک کردن حالت انتظار
    waiting_for_admin.pop(user_id, None)
    waiting_for_delete_admin.pop(user_id, None)
    
    if is_admin(callback.from_user.id):

        has_manager_access  = is_manager(callback.from_user.id)

        admin_kb = []
        
        # دکمه آمار ربات (برای همه ادمین‌ها)
        admin_kb.append([KeyboardButton(text="آمار ربات", icon_custom_emoji_id="5345901121376371010", style="Primary")])

        admin_kb.append([KeyboardButton(text="تنظیمات", icon_custom_emoji_id="5348292765325212780")])

        # فقط اگر مدیرکل هست، دکمه بخش ادمین‌ها رو نشون بده
        if has_manager_access :
            admin_kb.append([
                KeyboardButton(text="بخش ادمین ها", icon_custom_emoji_id="5346136537123801643")
            ])

        admin_kb.append([
            KeyboardButton(text="مدیریت کاربران", icon_custom_emoji_id="5346267671065281783"),
        ])
        # دکمه‌های دیگر (برای همه ادمین‌ها)
        admin_kb.append([
            KeyboardButton(text="بخش اشتراک ها", icon_custom_emoji_id="5346267671065281783"),
            KeyboardButton(text="بخش قیمت ها", icon_custom_emoji_id="5348392971207194994")
        ])
        admin_kb.append([KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")])
        
        admin_kb_markup = ReplyKeyboardMarkup(
            keyboard=admin_kb,
            resize_keyboard=True
)

    await callback.answer("❌ عملیات لغو شد")
    
    await callback.message.answer(
        "ادمین گرامی به پنل مدیریت خوش آمدید، "
        "برای انجام عملیات مورد نظر یکی از دکمه های منو را انتخاب کنید.",
        reply_markup=admin_kb_markup
    )

# =========================================
#
#               callback منوی اصلی
#
# ==========================================





# ====================================================================================================================
#
#           callback کارت به کارت
#
# ====================================================================================================================
# در pay_cart_handler، اطلاعات پیام را ذخیره کنید
@dp.callback_query(F.data == "pay_cart")
async def pay_cart_handler(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    
    # ✅ فقط برای همکارها - محدودیت مبلغ واریز (حداقل 300 هزار تومان)
    is_partner = query.is_partner(user_id)
    card_number = query.get_setting("card_number") or "none"
    card_owner = query.get_setting("card_owner") or "none"
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "none")

    
    if is_partner:
        # اینجا هنوز مبلغ را نداریم، در مرحله وارد کردن مبلغ بررسی می‌کنیم
        pass
    
    # بررسی VIP بودن کاربر
    if not query.is_vip(user_id):
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⭐ درخواست عضویت VIP", callback_data="request_vip", style="primary")],
                [InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet_charge", style="danger")]
            ]
        )
        
        await callback.message.edit_text(
            "❌ **پرداخت کارت به کارت فقط برای کاربران VIP فعال است!**\n\n"
            "برای استفاده از این روش پرداخت، لطفاً درخواست عضویت VIP را ثبت کنید.",
            reply_markup=kb,
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    
    # حذف کیبورد شیشه‌ای قبلی
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    # ذخیره اطلاعات برای بررسی بعدی
    waiting_for_amount[user_id] = {
        "status": True,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id,
        "is_partner": is_partner,  # ✅ ذخیره وضعیت همکار

    }
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بازگشت", callback_data="wallet_charge", style="danger")]
        ]
    )
    
    text = (
        "💳 **پرداخت کارت به کارت**\n\n"
        "لطفاً مبلغ مورد نظر خود را جهت واریز به شماره کارت، وارد نمایید.\n\n"
        "✔️ **شرایط پرداخت:**\n"
    )

    if not is_partner:
        text += "• حداقل مبلغ مجاز: 10,000 تومان\n"
        text += "• لطفاً مبلغ را صرفاً به صورت عدد انگلیسی (بدون حرف یا کاما) ارسال کنید.\n\n"
        text += "▶ **مثال:** `50000`"
    
    # ✅ اضافه کردن شرط برای همکارها
    if is_partner:
        text += f"• همکاران عزیز: حداقل مبلغ واریز {min_partner_deposit:,} تومان می‌باشد\n"
    
        text += "• لطفاً مبلغ را صرفاً به صورت عدد انگلیسی (بدون حرف یا کاما) ارسال کنید.\n\n"
        text += "▶ **مثال:** `500000`"
    
    try:
        await callback.message.delete()
    except:
        pass
    
    msg = await callback.message.answer(text, reply_markup=kb, parse_mode="Markdown")
    await state.update_data(msg_id=msg.message_id)
    await callback.answer()



# هندلر دریافت مبلغ با قابلیت ویرایش
# فقط پیام‌های متنی را قبول کن
@dp.message(F.text, lambda m: waiting_for_amount.get(m.from_user.id) and waiting_for_amount[m.from_user.id].get("status") == True)
async def handle_amount_input(message: Message):
    user_id = message.from_user.id
    card_number = query.get_setting("card_number") or "6219-8600-0000-0000"
    card_owner = query.get_setting("card_owner") or "محمد"
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "300000")
    
    # دریافت اطلاعات ذخیره شده
    data = waiting_for_amount.get(user_id)
    if not data or not data.get("status"):
        return
    
    amount_text = message.text.strip()
    amount_text = amount_text.replace(",", "").replace(" ", "")
    
    if not amount_text.isdigit():
        await message.answer("❌ فقط عدد انگلیسی وارد کنید!\nمثال: 50000")
        return
    
    amount = int(amount_text)
    
    # ✅ بررسی حداقل مبلغ عمومی (10,000 تومان)
    if amount < 10000:
        await message.answer(f"❌ حداقل مبلغ 10,000 تومان است!\nشما وارد کردید: {amount} تومان")
        return
    
    # ✅ بررسی برای همکارها (حداقل مبلغ واریز 300,000 تومان)
    is_partner = data.get("is_partner", False)
    card_number = query.get_setting("card_number") or "none"
    card_owner = query.get_setting("card_owner") or "none"
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "none")
    
    if is_partner and amount < min_partner_deposit:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet_charge", style="danger")]
            ]
        )
        await message.answer(
            f"❌ **همکار گرامی، حداقل مبلغ واریز {min_partner_deposit:,} تومان است!**\n\n"
            f"💰 مبلغ وارد شده: `{amount:,}` تومان\n"
            f"💰 حداقل مبلغ مجاز برای همکاران: `{min_partner_deposit:,}` تومان\n\n"
            f"✅ لطفاً مبلغ {min_partner_deposit:,} تومان یا بیشتر وارد کنید.",
            reply_markup=kb,
            parse_mode="Markdown"
        )
        return
    
    # ادامه کد قبلی (پاک کردن وضعیت و ادامه پرداخت)
    waiting_for_amount.pop(user_id, None)
    user_payments[user_id] = amount
    
    # ... بقیه کد ...
    
    reply_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348191451341668809", style="danger")]
        ],
        resize_keyboard=True
    )

    copy_amount = f"{amount}0"  # یا f"{amount}0"

    
    # دکمه تغییر مبلغ
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="کپی مبلغ به ریال",  copy_text={"text": copy_amount}),
                InlineKeyboardButton(text="کپی شماره کارت",  copy_text={"text": card_number}),
             ],
            [InlineKeyboardButton(text="تغییر مبلغ", callback_data="change_amount", icon_custom_emoji_id="5348224471050238603",style="primary")],
        ]
    )

    card_number_1 = query.format_card_number(card_number)
    
    text = f"""🧾 پیش‌فاکتور واریز بانکی

💰 مبلغ قابل پرداخت: {amount:,} تومان

💳 شماره کارت جهت واریز:
▶ {card_number_1}
👤 به‌نام: {card_owner}

📋 مرحله نهایی:
لطفاً مبلغ دقیق را به کارت فوق واریز نموده و سپس تصویر واضح فیش بانکی خود را همینجا ارسال کنید."""
    
    # حذف پیام عددی کاربر
    try:
        await message.delete()
    except:
        pass
    
    # حذف پیام درخواست مبلغ (پیام ربات قبلی)
    try:
        await bot.delete_message(
            chat_id=data["chat_id"],
            message_id=data["message_id"]
        )
    except:
        pass
    
    # ارسال پیام جدید
    await message.answer(text, reply_markup=inline_kb)
    await message.answer("برای بازگشت از دکمه زیر استفاده کنید:", reply_markup=reply_kb)
    
    

    

# =========================================
# ارسال فیش به کانال (به جای ادمین شخصی)
# =========================================

CHANNEL_PAY = int(os.getenv("ID_CHANNEL_PAY", "-1001234567890"))

@dp.message(F.photo)
async def handle_payment_receipt(message: Message):
    user_id = message.from_user.id
    
    # بررسی نوع پرداخت - اول waiting_for_purchase رو بررسی کن
    purchase_data = waiting_for_purchase.get(user_id)
    
    if purchase_data:
        # این یک خرید اشتراک است
        amount = purchase_data["price"]
        payment_type = "subscription"
        title = "خرید اشتراک"
        callback_data = f"confirm_sub_payment_{user_id}_{amount}"
        reject_data = f"reject_sub_payment_{user_id}"
        
    else:
        # بررسی برای شارژ کیف پول
        payment_info = user_payments.get(user_id)
        
        if payment_info and isinstance(payment_info, dict):
            amount = payment_info.get("amount", 0)
            payment_type = payment_info.get("type", "wallet")
            title = "شارژ کیف پول"
            callback_data = f"confirm_wallet_payment_{user_id}_{amount}"
            reject_data = f"reject_wallet_payment_{user_id}"
        elif payment_info and isinstance(payment_info, (int, float)):
            amount = payment_info
            title = "شارژ کیف پول"
            callback_data = f"confirm_wallet_payment_{user_id}_{amount}"
            reject_data = f"reject_wallet_payment_{user_id}"
        else:
            await message.answer(
                "❌ شما در حال حاضر در فرآیند پرداخت نیستید.\n"
                "لطفاً ابتدا از بخش خرید اشتراک، روش پرداخت کارت به کارت را انتخاب کنید.\n\n"
                "یا اگر قصد شارژ کیف پول دارید، از بخش افزایش موجودی اقدام کنید.",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="🔙 بازگشت به منوی اصلی", callback_data="back_to_main")]
                    ]
                )
            )
            return
    
    photo = message.photo[-1]
    file_id = photo.file_id
    
    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="تایید  پرداخت", icon_custom_emoji_id="5348191451341668809", style="primary", callback_data=callback_data)],
            [InlineKeyboardButton(text="مشکل در پرداخت", icon_custom_emoji_id="5348362704572664028", style="danger", callback_data=reject_data)]
                ]
            )
    
    caption = (
        f"🧾 **درخواست {title}**\n\n"
        f"👤 **کاربر:** <code>{user_id}</code>\n"
        f"📝 **نام کاربری:** @{message.from_user.username}\n"
        f"💰 **مبلغ:** <code>{amount:,}</code> تومان\n\n"
        f"لطفاً پس از بررسی فیش، وضعیت را تایید یا رد کنید."
    )
    
    try:
        await bot.send_photo(
            chat_id=CHANNEL_PAY,
            photo=file_id,
            caption=caption,
            reply_markup=admin_kb,
            parse_mode="HTML"
        )
        
        await message.answer(
            "✅ **فیش بانکی شما با موفقیت ارسال شد!**\n\n"
            f"💰 مبلغ درخواستی: {amount:,} تومان\n\n"
            "🕐 پس از تایید ادمین، درخواست شما انجام خواهد شد.\n\n"
            "به منوی اصلی بازگشتید.",
            reply_markup=get_main_keyboard(user_id),
            parse_mode="HTML"
        )
        
        # پاک کردن وضعیت - فقط waiting_for_amount
        waiting_for_amount.pop(user_id, None)
        
    except Exception as e:
        print(f"❌ خطا در ارسال به کانال: {e}")
        await message.answer(
            "❌ **خطا در ارسال فیش!**\n\n"
            "متأسفانه فیش بانکی شما ارسال نشد.\n\n"
            "لطفاً بعداً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید.",
            parse_mode="HTML"
        )


@dp.callback_query(F.data.startswith("confirm_wallet_payment_"))
async def confirm_wallet_payment_callback(callback: CallbackQuery):
    """تایید پرداخت برای شارژ کیف پول (کارت به کارت)"""
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!")
    
    parts = callback.data.split("_")
    if len(parts) >= 4:
        user_id = int(parts[3])
        amount = int(parts[4])
        
        # افزایش موجودی کیف پول
        query.add_wallet(user_id, amount)
        
        # ✅ ثبت فاکتور برای افزایش موجودی
        username = ""
        try:
            user_info = await bot.get_chat(user_id)
            username = user_info.username or ""
        except:
            username = str(user_id)
        
        invoice_id = query.add_invoice(
            user_id=user_id,
            username=username,
            amount=amount,
            payment_method="card_to_card",
            subscription_id=None,
            invoice_type='wallet_charge'  # ✅ نوع افزایش موجودی
)
        
        ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ کیف پول شارژ شد", callback_data="none", style="success")],
            ]
        )
        
        # اطلاع به کاربر
        try:
            await bot.send_message(
                user_id,
                f"✅ **کیف پول شما شارژ شد!**\n\n"
                f"💰 مبلغ: {amount:,} تومان\n"
                f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                f"از اعتماد شما سپاسگزاریم.",
                parse_mode="HTML"
            )
        except:
            pass
        
        # ویرایش پیام در کانال
        await callback.message.edit_caption(
            caption=f"✅ **پرداخت تایید شد!**\n\n"
                    f"👤 کاربر: <code>{user_id}</code>\n"
                    f"💰 مبلغ: {amount:,} تومان\n"
                    f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                    f"✅ کیف پول کاربر شارژ شد.",
            reply_markup=ikb,
            parse_mode="HTML"
        )
        
        await callback.answer("✅ کیف پول شارژ شد", show_alert=True)

# =========================================
# دکمه بازگشت به منوی اصلی (از فاکتور)
# =========================================
@dp.message(F.text == "بازگشت به منوی اصلی")
async def back_to_main_from_factor(message: Message):
    user_id = message.from_user.id
    
    # پاک کردن وضعیت پرداخت
    user_payments.pop(user_id, None)
    waiting_for_amount.pop(user_id, None)
    
    # برگشت به منوی اصلی
    kb = get_main_keyboard(user_id)
    await message.answer(
        "به منوی اصلی بازگشتید.",
        reply_markup=kb
    )


# =========================================
# دکمه لغو پرداخت در فاکتور
# =========================================
@dp.callback_query(F.data == "cancel_payment")
async def cancel_payment_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # پاک کردن وضعیت پرداخت
    waiting_for_amount.pop(user_id, None)
    user_payments.pop(user_id, None)
    
    # برگشت به منوی کیف پول
    wallet_amount = query.get_wallet(user_id)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 کارت به کارت", icon_custom_emoji_id="5346227465876423936", style="success", callback_data="pay_cart")],
            [InlineKeyboardButton(text="🔄 تتراپی(به زودی)", icon_custom_emoji_id="5348191451341668809", style="primary", callback_data="none")]
        ]
    )
    
    text = (
        f"{{p_emoji23}} کیف پول شما\n\n"
        f"آیدی عددی: <code>{user_id}</code>\n"
        f"نام کاربری: @{callback.from_user.username}\n"
        f"{{p_emoji22}} موجودی: {wallet_amount} تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"روش‌های افزایش موجودی:\n\n"
        f"کارت به کارت:\n"
        f"{{p_emoji18}} موجودی شما پس از تایید ادمین شارژ می‌شود.\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"لطفاً روش افزایش موجودی را انتخاب کنید:"
    )
    
    await callback.message.edit_text(p(text), reply_markup=kb, parse_mode="HTML")
    await callback.answer("❌ پرداخت لغو شد", show_alert=True)


# =========================================
# دکمه تغییر مبلغ در فاکتور
# =========================================
@dp.callback_query(F.data == "change_amount")
async def change_amount_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # ذخیره وضعیت انتظار برای مبلغ جدید
    waiting_for_amount[user_id] = {
        "status": True,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id
    }
    
    # پاک کردن مبلغ قبلی
    user_payments.pop(user_id, None)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بازگشت", callback_data="back_to_wallet", style="danger")]
        ]
    )
    
    text = (
        "✏️ **تغییر مبلغ**\n\n"
        "لطفاً مبلغ جدید مورد نظر خود را وارد نمایید:\n\n"
        "• حداقل مبلغ مجاز: 10,000 تومان\n"
        "• مثال: `50000`"
    )
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()



# =========================================
# هندلر تایید و رد پرداخت توسط ادمین (دکمه‌ای)
# =========================================

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_payment_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!")
    
    parts = callback.data.split("_")
    
    # فرمت: confirm_sub_payment_{user_id}_{amount}
    if len(parts) >= 4:
        user_id = int(parts[3])
        amount = int(parts[4])
        
        username = ""
        try:
            if callback.message.caption:
                import re
                match = re.search(r'نام کاربری: @(\w+)', callback.message.caption)
                if match:
                    username = match.group(1)
        except:
            pass
        
        # دریافت اطلاعات از waiting_for_purchase (برای خرید اشتراک)
        purchase_data = waiting_for_purchase.get(user_id)
        
        if purchase_data:
            # ========== خرید اشتراک ==========
            panel = purchase_data["panel"]
            size = purchase_data["size"]
            user_type = purchase_data.get("user_type", "normal")
            
            # دریافت نام کاربری تلگرام
            telegram_username = ""
            try:
                user_info = await bot.get_chat(user_id)
                telegram_username = user_info.username or ""
            except:
                pass
            
            # تبدیل حجم به گیگابایت
            try:
                data_limit_gb = int(size.replace("gig", ""))
            except:
                data_limit_gb = 1
            
            # ========== ساخت اشتراک در پنل پاسارگارد ==========
            result = await create_user(user_id, telegram_username, data_limit_gb)
            
            if not result:
                ikb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="❌ خطا در ساخت اشتراک", callback_data="none", style="danger")],
                    ]
                )
                await callback.message.edit_caption(
                    caption=f"❌ **خطا در ساخت اشتراک!**\n\n"
                            f"👤 کاربر: <code>{user_id}</code>\n"
                            f"💰 مبلغ: {amount:,} تومان\n"
                            f"📦 اشتراک: {size}\n\n"
                            f"❌ اشتراک در پنل ساخته نشد.",
                    reply_markup=ikb,
                    parse_mode="HTML"
                )
                await callback.answer("❌ خطا در ساخت اشتراک!", show_alert=True)
                return
            
            # استخراج اطلاعات از پاسخ پنل
            sub_link = result.get("sub_link") or result.get("subscription_url")
            panel_username = result.get("panel_username") or result.get("username")
            
            if not sub_link or not panel_username:
                ikb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="❌ اطلاعات ناقص", callback_data="none", style="danger")],
                    ]
                )
                await callback.message.edit_caption(
                    caption=f"❌ **اطلاعات اشتراک دریافت نشد!**\n\n"
                            f"👤 کاربر: <code>{user_id}</code>\n"
                            f"💰 مبلغ: {amount:,} تومان\n\n"
                            f"❌ لطفاً با پشتیبانی تماس بگیرید.",
                    reply_markup=ikb,
                    parse_mode="HTML"
                )
                await callback.answer("❌ اطلاعات اشتراک دریافت نشد!", show_alert=True)
                return
            
            # ========== ذخیره اشتراک در دیتابیس محلی ==========
            size_names = {
                '1gig': '1 گیگ', '2gig': '2 گیگ', '3gig': '3 گیگ',
                '4gig': '4 گیگ', '5gig': '5 گیگ', '10gig': '10 گیگ',
                '30gig': '30 گیگ', '60gig': '60 گیگ',
                '100gig': '100 گیگ', '200gig': '200 گیگ'
            }
            
            success, sub_name = query.add_user_subscription(
                user_id=user_id,
                username=telegram_username,
                panel=panel,
                size=size,
                sub_link=sub_link,
                config=sub_link,
                price=amount,
                expiry_days=30,
                user_type=user_type,
                panel_username=panel_username
            )
            
            # دریافت ID اشتراک جدید
            import sqlite3
            conn = sqlite3.connect(query.data_users)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM user_subscriptions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))
            row = cursor.fetchone()
            conn.close()
            new_sub_id = row[0] if row else None
            
            # ثبت فاکتور
            invoice_id = None
            if success:
                invoice_id = query.add_invoice(
                    user_id=user_id,
                    username=telegram_username,
                    amount=amount,
                    payment_method="card_to_card",
                    subscription_id=new_sub_id,
                    invoice_type='subscription'
                )
            
            # دکمه مدیریت اشتراک برای کاربر
            if new_sub_id:
                user_kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="📋 مدیریت اشتراک", callback_data=f"manage_sub_{new_sub_id}", style="primary")],
                    ]
                )
            else:
                user_kb = None
            
            # ارسال پیام موفقیت به کاربر
            text = (
                f"✅ <b>پرداخت شما تایید شد!</b>\n\n"
                f"📛 <b>نام اشتراک:</b> <code>{sub_name}</code>\n"
                f"📦 اشتراک: {size_names.get(size, size)}\n"
                f"💰 مبلغ: {amount:,} تومان\n"
                f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"🔗 <b>لینک اشتراک (ساب):</b>\n"
                f"<code>{sub_link}</code>\n\n"
                f"📌 روی لینک ضربه بزنید و کپی کنید.\n"
                f"از اعتماد شما سپاسگزاریم!"
            )
            
            try:
                await bot.send_message(user_id, text, reply_markup=user_kb, parse_mode="HTML")
            except Exception as e:
                print(f"خطا در ارسال لینک به کاربر: {e}")
                short_text = text[:4000]
                await bot.send_message(user_id, short_text, parse_mode="HTML")
            
            # پاک کردن اطلاعات خرید
            waiting_for_purchase.pop(user_id, None)
            user_payments.pop(user_id, None)
            
            # دکمه تایید برای پیام کانال
            admin_ikb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="✅ پرداخت تایید شد - اشتراک ساخته شد", callback_data="none", style="success")],
                ]
            )
            
            # ویرایش پیام در کانال
            await callback.message.edit_caption(
                caption=f"✅ **پرداخت تایید شد!**\n\n"
                        f"👤 کاربر: <code>{user_id}</code>\n"
                        f"📝 نام کاربری: @{username}\n"
                        f"💰 مبلغ: {amount:,} تومان\n"
                        f"📦 اشتراک: {size_names.get(size, size)}\n"
                        f"📛 نام در پنل: <code>{panel_username}</code>\n\n"
                        f"✅ اشتراک ساخته شد و برای کاربر ارسال گردید.\n"
                        f"✅ تایید شده توسط: {callback.from_user.full_name}",
                reply_markup=admin_ikb,
                parse_mode="HTML"
            )
            
            await callback.answer("✅ پرداخت تایید شد و اشتراک ساخته گردید", show_alert=True)
            
        else:
            # ========== شارژ کیف پول ==========
            query.add_wallet(user_id, amount)
            
            # ثبت فاکتور برای افزایش موجودی
            username = ""
            try:
                user_info = await bot.get_chat(user_id)
                username = user_info.username or ""
            except:
                username = str(user_id)
            
            invoice_id = query.add_invoice(
                user_id=user_id,
                username=username,
                amount=amount,
                payment_method="card_to_card",
                subscription_id=None,
                invoice_type='wallet_charge'
            )
            
            ikb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="✅ کیف پول شارژ شد", callback_data="none", style="success")],
                ]
            )
            
            # اطلاع به کاربر
            try:
                await bot.send_message(
                    user_id,
                    f"✅ **کیف پول شما شارژ شد!**\n\n"
                    f"💰 مبلغ: {amount:,} تومان\n"
                    f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                    f"از اعتماد شما سپاسگزاریم.",
                    parse_mode="HTML"
                )
            except:
                pass
            
            # ویرایش پیام در کانال
            await callback.message.edit_caption(
                caption=f"✅ **پرداخت تایید شد!**\n\n"
                        f"👤 کاربر: <code>{user_id}</code>\n"
                        f"📝 نام کاربری: @{username}\n"
                        f"💰 مبلغ: {amount:,} تومان\n"
                        f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                        f"✅ کیف پول کاربر شارژ شد.\n"
                        f"✅ تایید شده توسط: {callback.from_user.full_name}",
                reply_markup=ikb,
                parse_mode="HTML"
            )
            
            await callback.answer("✅ کیف پول شارژ شد", show_alert=True)
            
    else:
        await callback.answer("❌ فرمت دستور صحیح نیست!")

@dp.callback_query(F.data.startswith("reject_"))
async def reject_payment_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("❌ شما دسترسی ندارید!")
    
    parts = callback.data.split("_")
    
    # فرمت: reject_sub_payment_{user_id} یا reject_wallet_payment_{user_id}
    if len(parts) >= 4:
        # user_id در آخرین قسمت قرار دارد (index 3)
        user_id = int(parts[3])
        
        ikb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="❌ پرداخت رد شد", callback_data="none", style="danger")],
            ]
        )
        
        username = ""
        try:
            if callback.message.caption:
                import re
                match = re.search(r'نام کاربری: @(\w+)', callback.message.caption)
                if match:
                    username = match.group(1)
        except:
            pass
        
        # تشخیص نوع پرداخت برای پیام مناسب
        payment_type = parts[1]  # "sub" یا "wallet"
        
        if payment_type == "sub":
            title = "خرید اشتراک"
        else:
            title = "شارژ کیف پول"
        
        new_caption = (
            f"❌ **پرداخت رد شد!**\n\n"
            f"👤 **کاربر:** <code>{user_id}</code>\n"
            f"📝 **نام کاربری:** @{username}\n"
            f"📋 **نوع پرداخت:** {title}\n\n"
            f"❌ رد شده توسط: {callback.from_user.full_name}\n"
            f"📅 تاریخ: {callback.message.date.strftime('%Y-%m-%d %H:%M')}"
        )
        
        await callback.message.edit_caption(
            caption=new_caption,
            reply_markup=ikb,
            parse_mode="HTML"
        )
        
        # اطلاع به کاربر
        try:
            await bot.send_message(
                user_id,
                f"❌ **پرداخت شما رد شد!**\n\n"
                f"نوع پرداخت: {title}\n\n"
                f"لطفاً با پشتیبانی تماس بگیرید.",
                parse_mode="HTML"
            )
        except:
            pass
        
        await callback.answer("❌ پرداخت رد شد")
    else:
        await callback.answer("❌ فرمت دستور صحیح نیست!")



# ==================================================
#================================================
@dp.message(F.text == "لیست ادمین‌ها")
async def show_admins(message: Message):
    if not is_manager(message.from_user.id):
        return await message.answer("❌ دسترسی ندارید!")
    
    admins = query.get_admin()
    if admins:
        text = "📋 لیست ادمین‌ها:\n\n"
        for admin in admins:
            text += f"• `{admin}`\n"
        await message.answer(text, parse_mode="Markdown")
    else:
        await message.answer("❌ هیچ ادمینی ثبت نشده است!")
#================================================
#================================================


# ===========================================================================================================================
# ===========================================================================================================================
# ===================================================  پرداخت با درگاه تتراپی  ============================================
# ===========================================================================================================================
# ===========================================================================================================================
import requests
import uuid
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

# تنظیمات تترا
# ================== تنظیمات تترا (اصلاح شده) ==================
TETRA_API_KEY = os.getenv("TETRA_API_KEY", "023086d7f0c93ec1ab170d40e15361b8")
TETRA_CREATE_URL = "https://tetra98.com/api/create_order"  # ✅ اصلاح شد
TETRA_VERIFY_URL = "https://tetra98.com/api/verify"        # ✅ اصلاح شد

# دیکشنری برای ذخیره وضعیت پرداخت تترا
tetra_payments = {}  # {user_id: {"amount": amount, "authority": authority, "hash_id": hash_id}}

# حالت FSM برای دریافت مبلغ
class TetraChargeState(StatesGroup):
    waiting_for_amount = State()


# ================== تابع ساخت فاکتور تترا ==================
def create_tetra_invoice(amount_toman: int, hash_id: str) -> dict:
    """ساخت فاکتور در درگاه تترا (مبلغ ورودی به تومان است، خودکار به ریال تبدیل می‌شود)"""
    
    # ✅ تبدیل تومان به ریال (ضرب در 10)
    amount_rial = amount_toman * 10
    
    payload = {
        "ApiKey": TETRA_API_KEY,
        "Hash_id": hash_id,
        "Amount": amount_rial,  # ✅ ارسال به ریال
        "Description": "شارژ کیف پول ربات وی‌پی‌ان",
        "Email": "user@example.com",
        "Mobile": "09120000000",
        "CallbackURL": f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    }
    
    print(f"💰 تبدیل مبلغ: {amount_toman:,} تومان = {amount_rial:,} ریال")
    
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(
            TETRA_CREATE_URL,
            json=payload,
            headers=headers,
            timeout=30
        )
        print(f"📡 پاسخ تترا: {response.text}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ خطا در ایجاد فاکتور تترا: {e}")
        return None


# ================== تابع تأیید پرداخت تترا ==================
def verify_tetra_payment(authority: str) -> dict:
    """تأیید پرداخت در درگاه تترا"""
    payload = {
        "ApiKey": TETRA_API_KEY,
        "authority": authority
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(
            TETRA_VERIFY_URL,
            json=payload,
            headers=headers,
            timeout=30
        )
        print(f"📡 پاسخ تأیید تترا: {response.text}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ خطا در تأیید پرداخت تترا: {e}")
        return None


# ================== شروع فرآیند پرداخت تترا ==================
@dp.callback_query(F.data == "pay_TetraPay")
async def tetra_charge_start(callback: CallbackQuery, state: FSMContext):
    """شروع فرآیند شارژ کیف پول با تترا"""
    await callback.answer()
    
    user_id = callback.from_user.id
    is_partner = query.is_partner(user_id)
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "300000")
    
    # حذف کیبورد قبلی
    try:
        await bot.send_message(
            chat_id=user_id,
            text="",
            reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
        )
    except:
        pass
    
    # ذخیره اطلاعات برای بررسی بعدی
    tetra_payments[user_id] = {
        "status": True,
        "is_partner": is_partner,
        "message_id": callback.message.message_id,
        "chat_id": callback.message.chat.id,
        "payment_type": "wallet"  # ✅ مشخص کردن نوع پرداخت
    }
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="بازگشت", icon_custom_emoji_id="5348027727188344540", style="danger", callback_data="wallet_charge")]
        ]
    )
    
    text = (
        "💳 **پرداخت با درگاه آنلاین تترا**\n\n"
        "لطفاً مبلغ مورد نظر خود را **به تومان** وارد نمایید.\n\n"
        "✔️ **شرایط پرداخت:**\n"
    )
    
    if not is_partner:
        text += "• حداقل مبلغ مجاز: 10,000 تومان\n"
        text += f"▶ **مثال:** <code>30000</code>"
    
    if is_partner:
        text += f"• همکاران عزیز: حداقل مبلغ واریز {min_partner_deposit:,} تومان می‌باشد\n"
        text += f"▶ **مثال:** <code>300000</code>"
    
    text += "\n\n⚠️ توجه: مبلغ وارد شده به تومان است و به ریال تبدیل خواهد شد."
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(text, reply_markup=kb, parse_mode="HTML")
    await state.set_state(TetraChargeState.waiting_for_amount)


# ================== دریافت مبلغ از کاربر ==================
@dp.message(TetraChargeState.waiting_for_amount)
async def tetra_process_amount(message: Message, state: FSMContext):
    """پردازش مبلغ وارد شده و ساخت فاکتور تترا"""
    user_id = message.from_user.id
    text = message.text.strip()
    
    if text == "بازگشت":
        await state.clear()
        tetra_payments.pop(user_id, None)
        await back_to_wallet_menu(message)
        return
    
    # اعتبارسنجی مبلغ (به تومان)
    try:
        amount = int(text.replace(",", "").replace("تومان", "").strip())
    except ValueError:
        await message.answer(
            "❌ لطفا یک عدد معتبر وارد کنید!\n"
            "مثال: 50000"
        )
        return
    
    # بررسی حداقل مبلغ
    if amount < 10000:
        await message.answer("❌ حداقل مبلغ شارژ 10,000 تومان است!")
        return

    
    
    # بررسی برای همکارها
    tetra_data = tetra_payments.get(user_id, {})
    is_partner = tetra_data.get("is_partner", False)
    min_partner_deposit = int(query.get_setting("min_partner_deposit") or "300000")
    
    if is_partner and amount < min_partner_deposit:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="بازگشت", icon_custom_emoji_id="5348027727188344540", style="danger", callback_data="wallet_charge")]
            ]
        )
        await message.answer(
            f"❌ **همکار گرامی، حداقل مبلغ واریز {min_partner_deposit:,} تومان است!**\n\n"
            f"💰 مبلغ وارد شده: `{amount:,}` تومان\n"
            f"💰 حداقل مبلغ مجاز برای همکاران: `{min_partner_deposit:,}` تومان\n\n"
            f"✅ لطفاً مبلغ {min_partner_deposit:,} تومان یا بیشتر وارد کنید.",
            reply_markup=kb,
            parse_mode="HTML"
        )
        return
    
    # تولید Hash_id یکتا
    hash_id = f"tetra_{user_id}_{uuid.uuid4().hex[:8]}"
    
    # ساخت فاکتور در تترا
    result = create_tetra_invoice(amount, hash_id)
    
    if not result or result.get("status") != "100":
        await message.answer(
            "❌ خطا در ایجاد فاکتور!\n"
            "لطفا چند لحظه دیگر تلاش کنید.",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")]],
                resize_keyboard=True,
                parse_mode="HTML"
            )
        )
        await state.clear()
        tetra_payments.pop(user_id, None)
        return
    
    authority = result.get("Authority")
    payment_url = result.get("payment_url_bot") or result.get("payment_url_web")
    tracking_id = result.get("tracking_id")
    
    # ذخیره اطلاعات پرداخت
    tetra_payments[user_id] = {
        "amount": amount,
        "hash_id": hash_id,
        "authority": authority,
        "tracking_id": tracking_id,
        "is_partner": is_partner
    }
    
    # حذف پیام عددی کاربر
    try:
        await message.delete()
    except:
        pass
    
    # حذف پیام درخواست مبلغ قبلی
    try:
        await bot.delete_message(
            chat_id=tetra_data.get("chat_id", message.chat.id),
            message_id=tetra_data.get("message_id", 0)
        )
    except:
        pass
    
    # ساخت کیبورد اینلاین برای پرداخت
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 پرداخت آنلاین", url=payment_url)],
            [InlineKeyboardButton(text="✅ تأیید پرداخت", callback_data=f"tetra_verify_{authority}")],
            [InlineKeyboardButton(text="🔙 انصراف", callback_data="tetra_cancel")]
        ]
    )
    
    # دکمه بازگشت به منوی اصلی
    reply_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")]
        ],
        resize_keyboard=True
    )
    
    text = (
        f"🧾 **پیش‌فاکتور پرداخت آنلاین**\n\n"
        f"💰 مبلغ قابل پرداخت: {amount:,} تومان\n"
        f"🆔 کد پیگیری: {tracking_id}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📌 **مراحل پرداخت:**\n"
        f"1️⃣ روی دکمه «پرداخت آنلاین» کلیک کنید\n"
        f"2️⃣ در صفحه باز شده، پرداخت را انجام دهید\n"
        f"3️⃣ پس از پرداخت موفق، روی دکمه «تأیید پرداخت» کلیک کنید\n\n"
        f"⚠️ توجه: حتماً پس از پرداخت موفق، دکمه تأیید را بزنید.\n"
        f"❌ در صورت عدم تأیید، موجودی شما به صورت خودکار اضافه نخواهد شد."
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")
    await message.answer("برای بازگشت از دکمه زیر استفاده کنید:", reply_markup=reply_kb)
    
    await state.clear()


# ================== هندلر تأیید پرداخت تترا ==================
@dp.callback_query(F.data.startswith("tetra_verify_"))
async def tetra_verify_payment(callback: CallbackQuery):
    """تأیید پرداخت تترا برای افزایش موجودی"""
    await callback.answer()
    
    user_id = callback.from_user.id
    authority = callback.data.replace("tetra_verify_", "")
    
    # دریافت اطلاعات پرداخت
    payment_data = tetra_payments.get(user_id)
    
    if not payment_data or payment_data.get("authority") != authority:
        await callback.message.answer(
            "❌ اطلاعات پرداخت یافت نشد!\n"
            "لطفا دوباره تلاش کنید."
        )
        return
    
    # تأیید پرداخت در تترا
    result = verify_tetra_payment(authority)
    
    if not result:
        await callback.message.answer(
            "❌ خطا در ارتباط با درگاه پرداخت!\n"
            "لطفا چند لحظه دیگر تلاش کنید."
        )
        return
    
    if result.get("status") == "100":
        # پرداخت موفق
        amount_toman = payment_data.get("amount_toman") or (payment_data.get("amount", 0) // 10)  # اگر ریال ذخیره شده بود
        
        # اگر amount_toman نداریم، از amount ریال محاسبه کن
        if not amount_toman:
            amount_rial = payment_data.get("amount", 0)
            amount_toman = amount_rial // 10
        
        # افزایش موجودی کیف پول (به تومان)
        success = query.add_wallet(user_id, amount_toman)
        
        if success:
            # ثبت فاکتور در دیتابیس
            invoice_id = query.add_invoice(
                user_id=user_id,
                username=callback.from_user.username or "",
                amount=amount_toman,  # ✅ تومان
                payment_method="tetra",
                subscription_id=None,
                invoice_type="wallet_charge"
            )
            
            # نمایش پیام موفقیت
            await callback.message.answer(
                f"✅ **پرداخت موفق!**\n\n"
                f"💰 مبلغ {amount_toman:,} تومان به کیف پول شما افزوده شد.\n"
                f"🧾 کد فاکتور: <code>{invoice_id}</code>\n\n"
                f"موجودی فعلی کیف پول: {query.get_wallet(user_id):,} تومان",
                parse_mode="HTML",
                reply_markup=ReplyKeyboardMarkup(
                    keyboard=[[KeyboardButton(text="بازگشت به منوی اصلی", icon_custom_emoji_id="5348027727188344540", style="danger")]],
                    resize_keyboard=True
                )
            )
            
            # حذف پیام قبلی
            try:
                await callback.message.delete()
            except:
                pass
            
            # پاک کردن اطلاعات پرداخت
            tetra_payments.pop(user_id, None)
        else:
            await callback.message.answer(
                "❌ خطا در افزایش موجودی!\n"
                "لطفا با پشتیبانی تماس بگیرید."
            )
    else:
        error_message = result.get("message", "پرداخت ناموفق بود!")
        await callback.message.answer(
            f"❌ **پرداخت ناموفق!**\n\n"
            f"دلیل: {error_message}\n\n"
            f"لطفا دوباره تلاش کنید.",
            parse_mode="HTML"
        )


# ================== هندلر انصراف از پرداخت تترا ==================
@dp.callback_query(F.data == "tetra_cancel")
async def tetra_cancel_payment(callback: CallbackQuery):
    await callback.answer()
    
    user_id = callback.from_user.id
    
    # پاک کردن اطلاعات پرداخت
    tetra_payments.pop(user_id, None)
    
    # برگشت به منوی کیف پول
    await back_to_wallet_menu(callback.message)
    
    try:
        await callback.message.delete()
    except:
        pass


# ================== تابع برگشت به منوی کیف پول ==================
async def back_to_wallet_menu(message):
    """برگشت به منوی کیف پول"""
    user_id = message.from_user.id
    wallet_amount = query.get_wallet(user_id)
    
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 کارت به کارت", callback_data="pay_cart")],
            [InlineKeyboardButton(text="🔄 پرداخت آنلاین (تترا)", callback_data="pay_tetra")]
        ]
    )
    
    text = (
        f"👛 **کیف پول شما**\n\n"
        f"🆔 آیدی عددی: <code>{user_id}</code>\n"
        f"📝 نام کاربری: @{message.from_user.username}\n"
        f"💰 موجودی: {wallet_amount:,} تومان\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"**روش‌های افزایش موجودی:**\n\n"
        f"💳 کارت به کارت: پس از تایید ادمین شارژ می‌شود\n"
        f"🔄 پرداخت آنلاین: شارژ فوری و خودکار\n\n"
        f"لطفاً روش افزایش موجودی را انتخاب کنید:"
    )
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")
# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================





# ===========================================================
#
# 
#                    callback اخرین منو
#
#
# ============================================================
@dp.callback_query(F.data == "none")
async def disabled_button_handler(callback: CallbackQuery):
    await callback.answer("⚠️ این بخش به زودی فعال می‌شود!")

@dp.callback_query(F.data == "null")
async def disabled_button_handler(callback: CallbackQuery):
    await callback.answer("این اینلاین برای نمایش است و عملکردی ندارد.")

# ================================
# هندلر پیام‌ به منوی اصلی
# ================================
@dp.message(F.text == "بازگشت به منوی اصلی")
async def back_to_main_menu(message: Message):
    user_id = message.from_user.id
    
    # پاک کردن همه وضعیت‌ها
    waiting_for_purchase.pop(user_id, None)
    user_payments.pop(user_id, None)
    waiting_for_amount.pop(user_id, None)
    waiting_for_sub.pop(user_id, None)
    waiting_for_delete_sub.pop(user_id, None)
    waiting_for_admin.pop(user_id, None)
    waiting_for_delete_admin.pop(user_id, None)
    
    # برگشت به منوی اصلی
    kb = get_main_keyboard(user_id)
    await message.answer(
        "به منوی اصلی بازگشتید.",
        reply_markup=kb
    )


# ================================
# هندلر پیام‌های نامعتبر
# ================================
@dp.message(F.text)
async def handle_all_messages(message: Message):
    # اگر کاربر در وضعیت انتظار برای ادمین یا اشتراک نیست
    if not waiting_for_admin.get(message.from_user.id) and \
       not waiting_for_delete_admin.get(message.from_user.id) and \
       not waiting_for_sub.get(message.from_user.id) and \
       not waiting_for_delete_sub.get(message.from_user.id) and \
       not waiting_for_amount.get(message.from_user.id) and \
       not user_payments.get(message.from_user.id):
        
        # اگر دکمه‌ای نبود، پیام خطا بده
        await message.answer(
            "❌ لطفا از دکمه‌های منو استفاده کنید.\n"
            "اگر دستوری وجود ندارد از /start استفاده کنید."
        )




@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    raw = request.get_data().decode("utf-8")
    print(f"📦 Raw update: {raw}")  # Log the full payload
    update = types.Update.de_json(raw)
    print(f"✅ Parsed update: {update}")  # Log the parsed object
    bot.process_new_updates([update])
    return "OK", 200


@app.route("/")
def index():
    return "Bot is running!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
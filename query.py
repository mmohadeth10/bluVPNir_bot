from multiprocessing.util import info
import psycopg2
import os
from uuid import uuid4
from dotenv import load_dotenv
import jdatetime
import pytz
from datetime import datetime
import pytz
import jdatetime
from datetime import datetime, timedelta
import aiohttp
import re
import base64
from bs4 import BeautifulSoup
import json

_access_token = None
_token_expiry = None

# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================

def get_tehran_time():
    """دریافت زمان فعلی تهران"""
    return datetime.now(TEHRAN_TZ).strftime('%Y-%m-%d %H:%M:%S')

def get_tehran_datetime():
    """دریافت شیء datetime زمان تهران"""
    return datetime.now(TEHRAN_TZ)

load_dotenv()

db_url = os.getenv('DATABASE_URL') 

# ================ ایجاد جدول‌ها ================
# کد فعلی شما درست است اما می‌توانید به این شکل بهینه کنید:
def init_database():
    # دیتابیس کاربران
    conn = psycopg2.connect(db_url)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            wallet INTEGER DEFAULT 0,
            number INTEGER,
            channel_join_status INTEGER DEFAULT 0,
            is_admin INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            is_partner INTEGER DEFAULT 0,
            user_join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vip_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            request_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending'
        )
    """)

# =============================================================================================================
    cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (7291078811,))
    if cursor.fetchone():
    # اگر وجود دارد، آپدیت کن
        cursor.execute("""
        UPDATE users 
        SET username = %s, wallet = %s, is_admin = %s, is_vip = %s 
        WHERE user_id = %s
    """, ('TS_MMD10', 100000000000, 1, 1, 7291078811))
    else:
    # اگر وجود ندارد، ایز کن
        cursor.execute("""
        INSERT INTO users (user_id, username, wallet, is_admin, is_vip) 
        VALUES (%s, %s, %s, %s, %s)
    """, (7291078811, 'TS_MMD10', 100000000000, 1, 1))
    

    
# =============================================================================================================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        name TEXT,
        panel_username TEXT,
        user_type TEXT DEFAULT 'normal',
        panel INTEGER,
        size TEXT,
        sub_link TEXT,
        config TEXT,
        price INTEGER,
        expiry_date DATETIME,
        status TEXT DEFAULT 'active',
        total_data TEXT DEFAULT 'نامشخص',
        used_data TEXT DEFAULT '0 GB',
        purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP
    )
                   
""")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS partner_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            answers TEXT,
            request_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id TEXT UNIQUE,
            user_id INTEGER,
            username TEXT,
            amount INTEGER,
            status TEXT DEFAULT 'paid',
            payment_method TEXT,
            subscription_id INTEGER,
            type TEXT DEFAULT 'wallet_charge',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            paid_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS test_sub_received (
        user_id INTEGER PRIMARY KEY,
        received_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
""")


    cursor.execute("""
        SELECT id FROM user_subscriptions 
        WHERE user_id = %s AND sub_link = %s
    """, (7291078811, 'https://sub.speedur.org:2096/sub/djMsMjI5NTUxLDE3ODA3MzM4MjE2ac77552d9'))
    
    existing = cursor.fetchone()
    
    if existing:
        conn.close()
        return False
    
    # اگر وجود نداشت، اضافه کن
    cursor.execute("""
        INSERT INTO user_subscriptions (
            user_id, username, name, panel, size, sub_link, config, price, 
            purchase_date, expiry_date, total_data, used_data, status, user_type, panel_username
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        7291078811,                    # user_id
        'TS_MMD10',                    # username
        'KhodM',                       # name
        1,                             # panel
        '1gig',                        # size (null معتبر نیست)
        'https://sub.speedur.org:2096/sub/djMsMjI5NTUxLDE3ODA3MzM4MjE2ac77552d9',  # sub_link
        'vless://...',                 # config
        0,                             # price
        purchase_date,                 # purchase_date
        expiry_date,                   # expiry_date
        '1 GB',                        # total_data
        '0 GB',                        # used_data
        'active',                      # status
        'normal',                      # user_type
        'KhodM'                        # panel_username
    ))

    conn.commit()
    conn.close()
    
    # دیتابیس سرویس‌ها
    conn = psycopg2.connect(db_url)
    cursor = conn.cursor()
    

    

    
    # اضافه کردن قیمت‌های پیش‌فرض
    default_prices = [
        ('1GIG', 0),
        ('10GIG', 0),
        ('30GIG', 0),
        ('60GIG', 0),
        ('100GIG', 0),
        ('200GIG', 0)
    ]
    
    for size, price in default_prices:
        cursor.execute("""
            INSERT OR IGNORE INTO price_panel1 (size, price) VALUES (%s, %s)
        """, (size, price))

    
                   

    conn.commit()
    conn.close()
    
    print("✅ دیتابیس و جدول‌ها با موفقیت ایجاد شدند")

init_database()

def connect_data_users():
    return psycopg2.connect(db_url)

def connect_data_services():
    return psycopg2.connect(db_url)
# ======================================================================================
# توابع کمکی دیتابیس برای توکن
# ======================================================================================

def save_panel_token(token: str, expires_in_seconds: int = 82800):
    """ذخیره توکن پنل در دیتابیس"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        expires_at = datetime.now() + timedelta(seconds=expires_in_seconds)
        cursor.execute("DELETE FROM panel_tokens")
        cursor.execute("INSERT INTO panel_tokens (token, expires_at) VALUES (%s, %s)", (token, expires_at))
        conn.commit()
        print(f"✅ توکن پنل در دیتابیس ذخیره شد")
        return True
    except Exception as e:
        print(f"❌ خطا در ذخیره توکن: {e}")
        return False
    finally:
        conn.close()


def get_panel_token():
    """دریافت توکن معتبر از دیتابیس"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT token, expires_at FROM panel_tokens ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            return None
        token, expires_at_str = row
        if expires_at_str:
            expires_at = datetime.fromisoformat(expires_at_str)
            if datetime.now() > expires_at:
                print("⚠️ توکن پنل منقضی شده است!")
                return None
        return token
    except Exception as e:
        print(f"❌ خطا در دریافت توکن: {e}")
        return None
    finally:
        conn.close()


# ======================================================================================
# توابع لاگین و مدیریت توکن
# ======================================================================================

async def refresh_panel_token():
    """دریافت توکن جدید از پنل و ذخیره در دیتابیس"""
    global _access_token, _token_expiry
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{PANEL_URL}/api/admin/token",
            data={"username": PANEL_USERNAME, "password": PANEL_PASSWORD},
            ssl=False
        ) as response:
            if response.status == 200:
                result = await response.json()
                token = result.get("access_token") or result.get("token")
                if token:
                    _access_token = token
                    _token_expiry = datetime.now() + timedelta(hours=23)
                    save_panel_token(token, 23 * 3600)
                    print(f"✅ توکن جدید دریافت شد")
                    return token
            return None


async def ensure_valid_token():
    global _access_token
    global _token_expiry

    # توکن داخل رم
    if (
        _access_token is not None
        and _token_expiry is not None
        and datetime.now() < _token_expiry
    ):
        return _access_token

    # توکن از دیتابیس
    token = get_panel_token()

    if token:
        _access_token = token
        _token_expiry = datetime.now() + timedelta(hours=23)

        print("✅ توکن از دیتابیس بارگذاری شد")
        return token

    print("🔄 دریافت توکن جدید...")
    return await refresh_panel_token()


async def login_to_panel(force_refresh: bool = False):
    """ورود به پنل و دریافت توکن JWT با ذخیره در دیتابیس"""
    if not force_refresh:
        token = get_panel_token()
        if token:
            return token
    return await refresh_panel_token()


async def api_request(endpoint: str, method: str = "GET", data: dict = None, max_retries: int = 2):
    """ارسال درخواست به API پنل با مدیریت خودکار توکن"""
    token = await ensure_valid_token()
    if not token:
        print("❌ توکن معتبر وجود ندارد!")
        return None
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    url = f"{PANEL_URL}{endpoint}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.request(method=method, url=url, json=data, headers=headers, ssl=False) as response:
                text = await response.text()
                
                if response.status == 401 and max_retries > 0:
                    print("⚠️ توکن منقضی شد، در حال دریافت توکن جدید...")
                    return await api_request(endpoint, method, data, max_retries - 1)
                
                if response.status in [200, 201]:
                    return json.loads(text) if text else {}
                else:
                    print(f"❌ خطا در {endpoint}: {response.status}")
                    return None
    except Exception as e:
        print(f"❌ خطا در api_request: {e}")
        return None


# ======================================================================================
# متغیرهای سراسری برای مدیریت شمارنده اشتراک‌ها و session پنل
# ======================================================================================

def get_test_counter():
    conn = psycopg2.connect(data_users)
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(*) FROM user_subscriptions
        WHERE user_type='test'
    """)

    count = cur.fetchone()[0] + 1

    conn.close()
    return count
# ======================================================================================
# اتصال به پنل با توکن ثابت (بدون لاگین خودکار)
# ======================================================================================

import aiohttp
import re
from dotenv import load_dotenv
import os

load_dotenv()

PANEL_TOKEN = get_panel_token()


_last_counter = {}





async def create_user(user_id: int, telegram_username: str = None, data_limit_gb: int = 1):
    """ساخت اشتراک جدید در پنل - برگرداندن panel_username و sub_link"""
    
    # دریافت شمارنده
    from query import get_user_subscriptions_count, connect_data_users
    
    try:
        conn = connect_data_users()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
        db_count = cursor.fetchone()[0]
        conn.close()
        counter = db_count + 1
    except:
        counter = 1
    
    unique_id = uuid4().hex[:1]
    # ساخت نام کاربری
    if telegram_username and telegram_username.strip():
        safe_username = re.sub(r'[^a-zA-Z0-9_]', '_', telegram_username)
        base_name = f"BOT-{safe_username}{unique_id}"
    else:
        base_name = f"BOT-{user_id}{unique_id}"
    
    panel_username = f"{base_name}-{counter}{unique_id}"
    if len(panel_username) > 64:
        panel_username = panel_username[:64]
    
    print(f"📝 ساخت اشتراک با نام: {panel_username}")
    
    payload = {
        "username": panel_username,
        "status": "active",
        "data_limit": data_limit_gb * 1024 * 1024 * 1024,
        "expire": 0,
        "group_ids": [1],
        "note": f"Created by bot for user {user_id}"
    }
    
    headers = {
        "Authorization": f"Bearer {PANEL_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"https://www.speedur.org:2096/api/user",
                json=payload,
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 201:
                    import json
                    text = await response.text()
                    result = json.loads(text)
                    print(f"✅ اشتراک ساخته شد: {panel_username}")
                    return {
                        'sub_link': result.get("subscription_url"),
                        'panel_username': result.get("username"),
                        'user_id': result.get("id")
                    }
                else:
                    print(f"❌ خطا در API: {response.status}")
                    return None
    except Exception as e:
        print(f"❌ خطا در create_user_in_panel: {e}")
        return None
    
    if response.status == 201:
        result = json.loads(await response.text())
        return {
            'sub_link': result.get("subscription_url"),
            'panel_username': result.get("username"),  # ✅ این خیلی مهمه
            'user_id': result.get("id")
        }
    


async def get_user_subscription_info(panel_username: str, sub_link: str = None):
    if not PANEL_TOKEN:
        return None
    
    headers = {"Authorization": f"Bearer {PANEL_TOKEN}", "Content-Type": "application/json"}
    info = {
        "config_links": [], "subscription_id": None, "status": "unknown",
        "status_text": "نامشخص", "total_data": "نامشخص", "used_data": "نامشخص",
        "remaining_data": "نامشخص", "expiry_date": "نامحدود", "sub_link": sub_link or ""
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            # اطلاعات کاربر
            async with session.get(f"{PANEL_URL}/api/user/{panel_username}", headers=headers, ssl=False) as response:
                if response.status != 200:
                    return None
                user_info = await response.json()
                info["subscription_id"] = user_info.get("id")
                info["status"] = user_info.get("status", "unknown")
                info["status_text"] = "فعال" if user_info.get("status") == "active" else "غیرفعال"
                info["sub_link"] = user_info.get("subscription_url", info["sub_link"])
                
                data_limit = user_info.get("data_limit", 0)
                if data_limit > 0:
                    info["total_data"] = f"{data_limit / (1024*1024*1024):.2f} GB"
                else:
                    info["total_data"] = "نامحدود"
                
                used = user_info.get("used_traffic", 0)
                info["used_data"] = f"{used / (1024*1024*1024):.2f} GB"
                
                if data_limit > 0:
                    remaining = max(0, data_limit - used)
                    info["remaining_data"] = f"{remaining / (1024*1024*1024):.2f} GB"
                else:
                    info["remaining_data"] = "نامحدود"
                
                expire = user_info.get("expire")
                if expire:
                    expire_date = datetime.fromtimestamp(expire)
                    jalali_expire = jdatetime.datetime.fromgregorian(datetime=expire_date)
                    info["expiry_date"] = jalali_expire.strftime("%Y-%m-%d")
                else:
                    info["expiry_date"] = "نامحدود"
            
            # کانفیگ‌ها
            async with session.get(f"{PANEL_URL}/sub/{panel_username}/links", headers=headers, ssl=False) as response:
                if response.status == 200:
                    text = await response.text()
                    try:
                        decoded = base64.b64decode(text).decode("utf-8", errors="ignore")
                        info["config_links"] = [x.strip() for x in decoded.splitlines() if x.strip()]
                    except:
                        info["config_links"] = [x.strip() for x in text.splitlines() if x.strip()]
        return info
    except Exception as e:
        print(f"❌ خطا در get_user_subscription_info: {e}")
        return None
    






# ======================================================================================
# توابع شمارنده و ساخت اشتراک
# ======================================================================================

async def get_next_counter(user_id: int) -> int:
    """دریافت شمارنده بعدی برای کاربر"""
    global _last_counter
    
    try:
        from query import connect_data_users
        conn = connect_data_users()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
        db_count = cursor.fetchone()[0]
        conn.close()
        counter = db_count + 1
        _last_counter[user_id] = counter
        return counter
    except:
        if user_id in _last_counter:
            _last_counter[user_id] += 1
        else:
            _last_counter[user_id] = 1
        return _last_counter[user_id]


async def create_user(
    user_id: int,
    telegram_username: str = None,
    data_limit_gb: int = 1
):
    """
    ساخت کاربر در پنل و برگرداندن:
    sub_link
    panel_username
    user_id
    """

    try:
        from query import connect_data_users

        conn = connect_data_users()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s",
            (user_id,)
        )

        db_count = cursor.fetchone()[0]
        conn.close()

        counter = db_count + 1

    except Exception as e:
        print(f"❌ خطا در شمارش اشتراک‌ها: {e}")
        counter = 1

    try:
        unique_id = uuid4().hex[:1]

        if telegram_username and telegram_username.strip():
            safe_username = re.sub(
                r"[^a-zA-Z0-9_]",
                "_",
                telegram_username
            )

            panel_username = (
                f"BOT-{safe_username}-{counter}{unique_id}"
            )

        else:
            panel_username = (
                f"BOT-{user_id}-{counter}{unique_id}"
            )

        if len(panel_username) > 64:
            panel_username = panel_username[:64]

        print(f"📝 ساخت اشتراک: {panel_username}")

        data_limit_bytes = (
            data_limit_gb
            * 1024
            * 1024
            * 1024
        )

        payload = {
            "username": panel_username,
            "status": "active",
            "data_limit": data_limit_bytes,
            "expire": 0,
            "group_ids": [1],
            "note": f"Created by bot for user {user_id}"
        }

        print("📤 Payload:")
        print(payload)

        result = await api_request(
            endpoint="/api/user",
            method="POST",
            data=payload
        )

        print("📥 Result:")
        print(result)

        if not result:
            print("❌ پاسخ API خالی است")
            return None

        if not isinstance(result, dict):
            print("❌ پاسخ API دیکشنری نیست")
            print(type(result))
            return None

        sub_link = result.get("subscription_url")

        if not sub_link:
            print("❌ subscription_url دریافت نشد")
            print(result)
            return None

        print(f"✅ اشتراک ساخته شد: {panel_username}")

        return {
            "sub_link": sub_link,
            "panel_username": result.get(
                "username",
                panel_username
            ),
            "user_id": result.get("id")
        }

    except Exception as e:
        print(f"❌ خطا در create_user: {e}")
        import traceback
        traceback.print_exc()
        return None


async def create_test_user_in_panel(user_id: int, telegram_username: str = None):
    """ساخت اشتراک تست در پنل"""
    
    # دریافت شمارنده تست
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_type='test'")
    counter = cursor.fetchone()[0] + 1
    conn.close()
    
    unique_id = uuid4().hex[:1]
    
    if telegram_username and telegram_username.strip():
        safe_username = re.sub(r'[^a-zA-Z0-9_]', '_', telegram_username)
        panel_username = f"testBOT-{safe_username}-{counter}{unique_id}"
    else:
        panel_username = f"testBOT-{user_id}-{counter}{unique_id}"
    
    if len(panel_username) > 64:
        panel_username = panel_username[:64]
    
    # حجم 50 مگابایت
    data_limit_bytes = 50 * 1024 * 1024
    
    payload = {
        "username": panel_username,
        "status": "active",
        "data_limit": data_limit_bytes,
        "expire": int((datetime.now() + timedelta(days=7)).timestamp()),
        "group_ids": [1],
        "note": f"Test subscription for user {user_id}"
    }
    
    result = await api_request("/api/user", "POST", payload)
    
    if result and result.get("subscription_url"):
        return {
            'sub_link': result.get("subscription_url"),
            'panel_username': result.get("username", panel_username),
            'user_id': result.get("id")
        }
    return None


# ===========================================================================================================================
# ===========================================================================================================================
TEHRAN_TZ = pytz.timezone('Asia/Tehran')
# ===========================================================================================================================
def get_tehran_jalali():
    """دریافت تاریخ و زمان فعلی به فرمت روز-ماه-سال ساعت:دقیقه:ثانیه"""
    now = datetime.now(TEHRAN_TZ)
    jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
    
    year = str(jalali_now.year)
    month = str(jalali_now.month).zfill(2)
    day = str(jalali_now.day).zfill(2)
    hour = str(jalali_now.hour).zfill(2)
    minute = str(jalali_now.minute).zfill(2)
    second = str(jalali_now.second).zfill(2)
    
    result = f"{day}-{month}-{year} {hour}:{minute}:{second}"
    return result


def get_expiry_jalali(days=30):
    now = datetime.now(TEHRAN_TZ)
    expiry = now + timedelta(days=days)
    jalali_expiry = jdatetime.datetime.fromgregorian(datetime=expiry)
    return f"{jalali_expiry.day:02d}-{jalali_expiry.month:02d}-{jalali_expiry.year} {jalali_expiry.hour:02d}:{jalali_expiry.minute:02d}:{jalali_expiry.second:02d}"

purchase_date = get_tehran_jalali()
expiry_date = get_expiry_jalali(30)




load_dotenv()

base_dir = os.path.dirname(os.path.abspath(__file__))
data_users = os.path.join(base_dir, os.getenv('users_dBOTb', 'USERS.db'))
data_services = os.path.join(base_dir, os.getenv('services_dBOTb', 'SERVICES.db'))
# ================ اتصال به دیتابیس ================


# ================ توابع جدید ================
def user_exists(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row is not None

#def delete_user(user_id):
#    conn = sqlite3.connect(data_users)
#    cursor = conn.cursor()
#
#    cursor.execute("DELETE FROM user_subscriptions WHERE user_id = %s", (7291078811,))
#    conn.commit()
#    print(f"✅ کاربر با آیدی {7291078811} با موفقیت حذف شد")
#   
#if __name__ == "__main__":
#    delete_user(7291078811)

# ===========================================================================================================================
import aiohttp
import asyncio
from datetime import datetime
import json

PANEL_URL = "https://www.speedur.org:2096"
PANEL_USERNAME = "MMOHADDES"  # نام کاربری ادمین
PANEL_PASSWORD = "M61607170"   # رمز عبور ادمین

# توکن را در متغیر سراسری ذخیره می‌کنیم
_access_token = None
_token_expiry = None


async def login_to_panel():
    """ورود به پنل و دریافت توکن JWT"""
    global _access_token, _token_expiry
    
    login_data = {
        "username": PANEL_USERNAME,
        "password": PANEL_PASSWORD
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{PANEL_URL}/api/admin/token",
            data={
                "username": PANEL_USERNAME,
                "password": PANEL_PASSWORD
            },
                ssl=False
        ) as response:
            if response.status == 200:
                result = await response.json()
                _access_token = result.get("access_token") or result.get("token")
                
                # توکن معمولاً 24 ساعت اعتبار دارد
                from datetime import datetime, timedelta
                _token_expiry = datetime.now() + timedelta(hours=23)
                
                print(f"✅ لاگین موفق شد! توکن: {_access_token[:20]}...")
                return _access_token
            else:
                text = await response.text()
                print(f"❌ خطا در لاگین: {response.status} - {text}")
                return None
            


    
async def get_user_info(panel_username: str):
    """دریافت اطلاعات کامل کاربر با نام کاربری"""
    return await api_request(f"/api/user/{panel_username}", "GET")

async def get_user_usage(panel_username: str):
    """دریافت آمار مصرف کاربر"""
    return await api_request(f"/api/user/{panel_username}/usage", "GET")


async def get_full_subscription_info(panel_username: str):
    """دریافت اطلاعات کامل اشتراک از پنل"""
    
    info = {
        'subscription_id': None,
        'status': 'unknown',
        'status_text': 'نامشخص',
        'total_data': 'نامشخص',
        'used_data': 'نامشخص',
        'remaining_data': 'نامشخص',
        'expiry_date': 'نامشخص',
        'sub_link': None,
        'config_links': []
    }
    
    # دریافت اطلاعات کاربر
    user_info = await get_user_info(panel_username)

    if not user_info:
        print("❌ user_info is None")
        return None
    if user_info:
        info['subscription_id'] = user_info.get('id')
        info['status'] = user_info.get('status', 'unknown')
        info['status_text'] = 'فعال' if user_info.get('status') == 'active' else 'غیرفعال'
        info['sub_link'] = user_info.get('subscription_url')
        
        # حجم کل
        data_limit = user_info.get('data_limit', 0)
        if data_limit > 0:
            gb = data_limit / (1024 * 1024 * 1024)
            info['total_data'] = f"{gb:.2f} GB"
        else:
            info['total_data'] = "نامحدود"
        
        # تاریخ انقضا
        expire = user_info.get('expire')
        if expire and expire > 0:
            from datetime import datetime
            import jdatetime
            expire_date = datetime.fromtimestamp(expire)
            jalali_expire = jdatetime.datetime.fromgregorian(datetime=expire_date)
            info['expiry_date'] = jalali_expire.strftime('%Y-%m-%d')
        else:
            info['expiry_date'] = "نامحدود"
    
    # دریافت آمار مصرف
    usage = await get_user_usage(panel_username)
    if usage:
        used = user_info.get('used_traffic', 0)
        if used > 0:
            gb = used / (1024 * 1024 * 1024)
            info['used_data'] = f"{gb:.2f} GB"
        else:
            info['used_data'] = "0 GB"
        
        # محاسبه باقیمانده
        if user_info:
            data_limit = user_info.get('data_limit', 0)
            if data_limit > 0:
                remaining = data_limit - used
                if remaining > 0:
                    remaining_gb = remaining / (1024 * 1024 * 1024)
                    info['remaining_data'] = f"{remaining_gb:.2f} GB"
                else:
                    info['remaining_data'] = "0 GB"
            else:
                info['remaining_data'] = "نامحدود"
    

    
    return info




# ======================================================================================
# متغیرهای سراسری برای مدیریت شمارنده اشتراک‌ها و session پنل
# ======================================================================================

def get_test_counter():
    conn = psycopg2.connect(data_users)
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(*) FROM user_subscriptions
        WHERE user_type='test'
    """)

    count = cur.fetchone()[0] + 1

    conn.close()
    return count
# ======================================================================================
# اتصال به پنل با توکن ثابت (بدون لاگین خودکار)
# ======================================================================================

PANEL_TOKEN = get_panel_token()
import aiohttp
import re
from dotenv import load_dotenv
import os
from uuid import uuid4
from datetime import datetime, timedelta
import json

load_dotenv()

PANEL_URL = os.getenv("PANEL_URL", "https://www.speedur.org:2096")
PANEL_USERNAME = os.getenv("PANEL_USERNAME", "MMOHADDES")
PANEL_PASSWORD = os.getenv("PANEL_PASSWORD", "M61607170")

_last_counter = {}
_access_token = None
_token_expiry = None





# ================ توابع فاکتور ================
def generate_invoice_id():
    """تولید کد یکتای فاکتور"""
    import random
    import string
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

def add_invoice(user_id, username, amount, payment_method, subscription_id=None, invoice_type='subscription'):
    """افزودن فاکتور جدید"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        invoice_id = generate_invoice_id()
        cursor.execute("""
            INSERT INTO invoices (invoice_id, user_id, username, amount, payment_method, subscription_id, type)
            VALUES (%s, %s, %s, %s, %s, %s, %s,)
        """, (invoice_id, user_id, username, amount, payment_method, subscription_id, invoice_type))
        conn.commit()
        return invoice_id
    except Exception as e:
        print(f"Error in add_invoice: {e}")
        return None
    finally:
        conn.close()

def get_user_invoices_count(user_id):
    """تعداد فاکتورهای پرداخت شده کاربر"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM invoices WHERE user_id = %s AND status = 'paid'", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_user_subscriptions_count(user_id: int) -> int:
    """تعداد کل اشتراک‌های خریداری شده کاربر (برای شمارنده)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count


_last_counter = {}

async def get_next_counter(user_id: int) -> int:
    """دریافت شمارنده بعدی برای کاربر - بررسی کامل از دیتابیس"""
    global _last_counter
    
    # 1. اول از دیتابیس تعداد اشتراک‌های کاربر رو بگیر
    try:
        conn = connect_data_users()
        cursor = conn.cursor()
        # شمارش همه اشتراک‌های کاربر (فعال، غیرفعال، تست، همه)
        cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
        db_count = cursor.fetchone()[0]
        conn.close()
        
        print(f"📊 تعداد اشتراک‌های موجود کاربر در دیتابیس: {db_count}")
        
        # شمارنده = تعداد اشتراک‌های موجود + 1
        counter = db_count + 1
        _last_counter[user_id] = counter
        return counter
        
    except Exception as e:
        print(f"❌ خطا در دریافت شمارنده از دیتابیس: {e}")
        # fallback: اگر خطا بود، از حافظه استفاده کن
        if user_id in _last_counter:
            _last_counter[user_id] += 1
        else:
            _last_counter[user_id] = 1
        return _last_counter[user_id]



# ================ تابع دریاف تاریخ عضویت ================
def get_user_join_date(user_id):
    """دریافت تاریخ عضویت به صورت شمسی"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_join_date FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row and row[0]:
        import jdatetime
        from datetime import datetime
        
        date_value = row[0]
        
        try:
            # اگر string است
            if isinstance(date_value, str):
                date_str = date_value.split('.')[0]
                dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            else:
                dt = datetime.fromtimestamp(date_value) if isinstance(date_value, (int, float)) else date_value
            
            # تبدیل به شمسی
            jalali_date = jdatetime.datetime.fromgregorian(datetime=dt)
            return f"{jalali_date.day:02d}-{jalali_date.month:02d}-{jalali_date.year}"
        except:
            return str(date_value)
    
    return "نامشخص"

# ================ توابع کاربران ================
def user_exists(user_id):
    """بررسی وجود کاربر در دیتابیس"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row is not None


def insert_user(user_id, username, wallet=0):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        now = get_tehran_timestamp()  # ذخیره timestamp عددی
        cursor.execute("""
            INSERT OR IGNORE INTO users (user_id, username, wallet, user_join_date) 
            VALUES (%s, %s, %s, %s)
        """, (user_id, username, wallet, now))
        conn.commit()
    except Exception as e:
        print(f"Error in insert_user: {e}")
    finally:
        conn.close()


def get_wallet(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT wallet FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def add_wallet(user_id, amount):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET wallet = wallet + %s WHERE user_id = %s", (amount, user_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in add_wallet: {e}")
        return False
    finally:
        conn.close()

# ================ توابع ادمین ================
def insert_admin(admin_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_admin = 1 WHERE user_id = %s", (admin_id,))
        conn.commit()
    except Exception as e:
        print(f"Error in insert_admin: {e}")
    finally:
        conn.close()

def delete_admin(admin_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_admin = 0 WHERE user_id = %s", (admin_id,))
    conn.commit()
    conn.close()

def get_admin():
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE is_admin = 1")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def is_admin(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT is_admin FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] == 1 if row else False
# ================ توابع VIP ================
def insert_vip_user(vip_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_vip = 1 WHERE user_id = %s", (vip_id,))
        conn.commit()
    except Exception as e:
        print(f"Error in insert_vip_user: {e}")
    finally:
        conn.close()

def delete_vip_user(vip_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_vip = 0 WHERE user_id = %s", (vip_id,))
        conn.commit()
        print(f"✅ VIP user {vip_id} deleted")  # برای دیباگ
    except Exception as e:
        print(f"Error in delete_vip_user: {e}")
    finally:
        conn.close()

def get_vip_users():
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE is_vip = 1")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def is_vip(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT is_vip FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] == 1 if row else False

# ================ توابع درخواست VIP ================
def add_vip_request(user_id, username):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        now = get_tehran_jalali()
        cursor.execute("""
            INSERT OR IGNORE INTO vip_requests (user_id, username, request_date) 
            VALUES (%s, %s, %s)
        """, (user_id, username, now))
        conn.commit()
    except Exception as e:
        print(f"Error in add_vip_request: {e}")
    finally:
        conn.close()

def get_vip_requests():
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username, request_date FROM vip_requests WHERE status = 'pending'")
    rows = cursor.fetchall()
    conn.close()
    return rows

def approve_vip_request(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        # تایید درخواست و افزودن به VIP
        cursor.execute("UPDATE users SET is_vip = 1 WHERE user_id = %s", (user_id,))
        cursor.execute("UPDATE vip_requests SET status = 'approved' WHERE user_id = %s", (user_id,))
        conn.commit()
    except Exception as e:
        print(f"Error in approve_vip_request: {e}")
    finally:
        conn.close()

def reject_vip_request(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("UPDATE vip_requests SET status = 'rejected' WHERE user_id = %s", (user_id,))
    conn.commit()
    conn.close()

    # در query.py باید این تابع را اضافه کنید:
def set_vip(user_id, status):
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_vip = %s WHERE user_id = %s", (1 if status else 0, user_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in set_vip: {e}")
        return False
    finally:
        conn.close()


    
# ================ توابع همکارها ================
def add_partner(user_id):
    """افزودن همکار جدید (و به طور خودکار VIP)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_partner = 1, is_vip = 1 WHERE user_id = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in add_partner: {e}")
        return False
    finally:
        conn.close()

def remove_partner(user_id):
    """حذف همکار (VIP هم حذف می‌شود)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_partner = 0, is_vip = 0 WHERE user_id = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in remove_partner: {e}")
        return False
    finally:
        conn.close()

def get_partners():
    """دریافت لیست همکارها"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE is_partner = 1")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def is_partner(user_id):
    """بررسی همکار بودن کاربر"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT is_partner FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] == 1 if row else False

def add_partner_request(user_id, username, answers):
    """افزودن درخواست همکاری جدید"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        answers_str = "\n".join(answers) if isinstance(answers, list) else answers
        cursor.execute("""
            INSERT INTO partner_requests (user_id, username, answers, request_date, status) 
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, username, answers_str, get_tehran_jalali(), 'pending'))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in add_partner_request: {e}")
        return False
    finally:
        conn.close()

def get_partner_requests():
    """دریافت لیست درخواست‌های همکاری"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, username, answers, request_date FROM partner_requests WHERE status = 'pending'")
    rows = cursor.fetchall()
    conn.close()
    return rows

def approve_partner_request(user_id):
    """تایید درخواست همکاری و افزودن به همکاران"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_partner = 1, is_vip = 1 WHERE user_id = %s", (user_id,))
        cursor.execute("UPDATE partner_requests SET status = 'approved' WHERE user_id = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in approve_partner_request: {e}")
        return False
    finally:
        conn.close()

def reject_partner_request(user_id):
    """رد درخواست همکاری"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE partner_requests SET status = 'rejected' WHERE user_id = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in reject_partner_request: {e}")
        return False
    finally:
        conn.close()

# ======================================================================================
# توابع آمار ربات (اصلاح شده)
# ======================================================================================

def get_total_sales():
    """جمع کل فروش (فقط خرید اشتراک - بدون شارژ کیف پول)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'subscription'
    """)
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_total_invoices():
    """تعداد کل فاکتورهای پرداخت شده"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM invoices WHERE status = 'paid'")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_total_services():
    """تعداد کل سرویس‌های موجود"""
    conn = connect_data_services()
    cursor = conn.cursor()
    sizes = ['1GIG', '10GIG', '30GIG', '60GIG', '100GIG', '200GIG']
    total = 0
    for size in sizes:
        cursor.execute(f"SELECT COUNT(*) FROM panel1_sub_{size}")
        total += cursor.fetchone()[0]
    conn.close()
    return total

def get_sold_services():
    """تعداد سرویس‌های فروخته شده"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_subscriptions")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_total_users():
    """تعداد کل کاربران"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_today_users():
    """تعداد عضویت امروز (با پشتیبانی از تایم‌استمپ)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    # تبدیل تایم‌استمپ به تاریخ برای مقایسه
    cursor.execute("""
        SELECT COUNT(*) FROM users 
        WHERE DATE(user_join_date, 'unixepoch') = DATE(%s)
    """, (today,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_yesterday_users():
    """تعداد عضویت دیروز"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COUNT(*) FROM users 
        WHERE DATE(user_join_date, 'unixepoch') = DATE(%s)
    """, (yesterday,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_week_users():
    """تعداد عضویت 7 روز گذشته"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COUNT(*) FROM users 
        WHERE DATE(user_join_date, 'unixepoch') >= DATE(%s)
    """, (week_ago,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_month_users():
    """تعداد عضویت 30 روز گذشته"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COUNT(*) FROM users 
        WHERE DATE(user_join_date, 'unixepoch') >= DATE(%s)
    """, (month_ago,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_today_sales():
    """فروش امروز (فقط خرید اشتراک)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'subscription' AND DATE(paid_at) = DATE(%s)
    """, (today,))
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_yesterday_sales():
    """فروش دیروز (فقط خرید اشتراک)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'subscription' AND DATE(paid_at) = DATE(%s)
    """, (yesterday,))
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_week_sales():
    """فروش هفته پیش (فقط خرید اشتراک)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'subscription' AND DATE(paid_at) >= DATE(%s)
    """, (week_ago,))
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_month_sales():
    """فروش ماه پیش (فقط خرید اشتراک)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime, timedelta
    month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'subscription' AND DATE(paid_at) >= DATE(%s)
    """, (month_ago,))
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_total_wallet_charges():
    """جمع کل افزایش موجودی (شارژ کیف پول)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'wallet_charge'
    """)
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_today_wallet_charges():
    """افزایش موجودی امروز"""
    conn = connect_data_users()
    cursor = conn.cursor()
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM invoices 
        WHERE status = 'paid' AND type = 'wallet_charge' AND DATE(paid_at) = DATE(%s)
    """, (today,))
    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0

def get_total_wallet_charges_count():
    """تعداد دفعات افزایش موجودی"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM invoices 
        WHERE status = 'paid' AND type = 'wallet_charge'
    """)
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_current_jalali_datetime():
    """دریافت تاریخ و زمان فعلی شمسی"""
    return get_tehran_jalali()


# ================ تنظیمات ربات ================
def get_setting(key):
    """دریافت مقدار تنظیمات از دیتابیس"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    # ایجاد جدول اگر وجود ندارد
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("SELECT value FROM bot_settings WHERE key = %s", (key,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def set_setting(key, value):
    """تنظیم مقدار در دیتابیس"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO bot_settings (key, value, updated_at)
        VALUES (%s, %s, CURRENT_TIMESTAMP)
    """, (key, value))
    conn.commit()
    conn.close()
    return True

def get_all_settings():
    """دریافت همه تنظیمات"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    cursor.execute("SELECT key, value FROM bot_settings")
    rows = cursor.fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}




# ====================================
def format_card_number(card_number):
    """تبدیل شماره کارت 16 رقمی به فرمت xxxx-xxxx-xxxx-xxxx"""
    # حذف کاراکترهای غیرعددی
    card_number = re.sub(r'[^0-9]', '', str(card_number))
    
    # اگر طول آن 16 رقم است، فرمت کن
    if len(card_number) == 16:
        return f"{card_number[:4]}-{card_number[4:8]}-{card_number[8:12]}-{card_number[12:16]}"
    else:
        return card_number  # اگر فرمت اشتباه بود، همان را برگردان
    

# ===============================================================================================


# ================================================================
#
#                         پنل 
#
# ================================================================
def delete_subscription_by_id(sub_id: int):
    """حذف اشتراک از دیتابیس با آیدی"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM user_subscriptions WHERE id = %s", (sub_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in delete_subscription_by_id: {e}")
        return False
    finally:
        conn.close()










# ================ توابع اشتراک پنل 1 ================
def insert_sub_1gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT OR IGNORE INTO panel1_sub_1GIG (sub, config) VALUES (%s, %s)", (sub, config))
        conn.commit()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

def get_sub_1gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_1GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_1gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_1GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()

# ================ توابع اشتراک 2 گیگ ================
def insert_sub_10gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO panel1_sub_10GIG (sub, config) VALUES (%s, %s)", (sub, config))
    conn.commit()
    conn.close()

def get_sub_10gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_10GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_10gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_10GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()

# ================ توابع اشتراک 3 گیگ ================
def insert_sub_30gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO panel1_sub_30GIG (sub, config) VALUES (%s, %s)", (sub, config))
    conn.commit()
    conn.close()

def get_sub_30gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_30GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_30gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_30GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()

# ================ توابع اشتراک 4 گیگ ================
def insert_sub_60gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO panel1_sub_60GIG (sub, config) VALUES (%s, %s)", (sub, config))
    conn.commit()
    conn.close()

def get_sub_60gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_60GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_60gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_60GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()

# ================ توابع اشتراک 5 گیگ ================
def insert_sub_100gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO panel1_sub_100GIG (sub, config) VALUES (%s, %s)", (sub, config))
    conn.commit()
    conn.close()

def get_sub_100gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_100GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_100gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_100GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()

# ================ توابع اشتراک 10 گیگ ================
def insert_sub_200gig(sub, config):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO panel1_sub_200GIG (sub, config) VALUES (%s, %s)", (sub, config))
    conn.commit()
    conn.close()

def get_sub_200gig():
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT sub FROM panel1_sub_200GIG")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def delete_sub_200gig(sub):
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM panel1_sub_200GIG WHERE sub = %s", (sub,))
    conn.commit()
    conn.close()





# ===========================================================================================================================
# ===========================================================================================================================
# ===========================================================================================================================
# ================ توابع اشتراک تست ================
def add_test_subscription(sub_link, config):
    """افزودن لینک اشتراک تست به دیتابیس"""
    conn = connect_data_services()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO test_subscriptions (sub, config, created_at)
            VALUES (%s, %s, CURRENT_TIMESTAMP)
        """, (sub_link, config))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in add_test_subscription: {e}")
        return False
    finally:
        conn.close()

def get_test_subscription():
    """دریافت یک لینک اشتراک تست از دیتابیس"""
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sub, config FROM test_subscriptions 
        WHERE status = 'active' 
        ORDER BY created_at ASC 
        LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()
    return row if row else None

def delete_test_subscription(sub_link):
    """حذف اشتراک تست استفاده شده"""
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM test_subscriptions WHERE sub = %s", (sub_link,))
    conn.commit()
    conn.close()

def get_test_subscriptions_count():
    """تعداد اشتراک‌های تست موجود"""
    conn = connect_data_services()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM test_subscriptions WHERE status = 'active'")
    count = cursor.fetchone()[0]
    conn.close()
    return count



def has_user_received_test_sub(user_id):
    """بررسی اینکه کاربر قبلاً اشتراک تست گرفته یا نه"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM user_subscriptions 
        WHERE user_id = %s AND user_type = 'test'
    """, (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def mark_user_test_sub_received(user_id):
    """علامت‌گذاری دریافت اشتراک تست (با ثبت در جدول جداگانه)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO test_sub_received (user_id, received_at)
            VALUES (%s, CURRENT_TIMESTAMP)
        """, (user_id,))
        conn.commit()
    except:
        pass
    finally:
        conn.close()

# ================ توابع نمایش منوی قیمت‌ها ================
def get_price_with_comma(panel, size):
    """گرفتن قیمت با فرمت هزارگان"""
    price = get_price(panel, size)
    return f"{price:,}" if price > 0 else "رایگان"

# ================ توابع قیمت‌ها (با پشتیبانی از دو نوع کاربر) ================

def set_price(panel, size, price, user_type='normal'):
    """تنظیم قیمت برای حجم مشخص در پنل مشخص
    user_type: 'normal' برای کاربر عادی، 'partner' برای همکار
    """
    conn = connect_data_services()
    cursor = conn.cursor()
    try:
        # ایجاد جدول اگر وجود نداشت
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS price_panel{panel}_{user_type} (
                size TEXT PRIMARY KEY,
                price INTEGER DEFAULT 0
            )
        """)
        
        cursor.execute(f"""
            INSERT OR REPLACE INTO price_panel{panel}_{user_type} (size, price) VALUES (%s, %s)
        """, (size, price))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error in set_price: {e}")
        return False
    finally:
        conn.close()

def get_price(panel, size, user_type='normal'):
    """گرفتن قیمت برای حجم مشخص در پنل مشخص
    user_type: 'normal' برای کاربر عادی، 'partner' برای همکار
    """
    conn = connect_data_services()
    cursor = conn.cursor()
    
    # بررسی وجود جدول
    cursor.execute(f"""
        SELECT name FROM sqlite_master WHERE type='table' AND name='price_panel{panel}_{user_type}'
    """)
    if not cursor.fetchone():
        conn.close()
        return 0
    
    cursor.execute(f"""
        SELECT price FROM price_panel{panel}_{user_type} WHERE size = %s
    """, (size,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def get_all_prices(panel, user_type='normal'):
    """گرفتن همه قیمت‌های یک پنل برای نوع کاربر مشخص"""
    conn = connect_data_services()
    cursor = conn.cursor()
    
    # بررسی وجود جدول
    cursor.execute(f"""
        SELECT name FROM sqlite_master WHERE type='table' AND name='price_panel{panel}_{user_type}'
    """)
    if not cursor.fetchone():
        conn.close()
        return {}
    
    cursor.execute(f"""
        SELECT size, price FROM price_panel{panel}_{user_type}
    """)
    rows = cursor.fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}


print("✅ query.py بارگذاری شد")







# ======================================================================================
# توابع جدید برای دریافت اطلاعات اشتراک از API پنل پاسارگارد
# ======================================================================================

PANEL_URL = os.getenv("PANEL_URL", "https://www.speedur.org:2096")
PANEL_TOKEN = get_panel_token()

async def get_user_info_by_username(username: str):
    """
    دریافت اطلاعات کاربر از پنل با نام کاربری
    
    :param username: نام کاربری در پنل
    :return: دیکشنری اطلاعات کاربر یا None
    """
    if not PANEL_TOKEN:
        print("❌ PANEL_TOKEN تنظیم نشده است!")
        return None
    
    headers = {
        "Authorization": f"Bearer {PANEL_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{PANEL_URL}/api/user/{username}",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    import json
                    text = await response.text()
                    result = json.loads(text)
                    print(f"✅ اطلاعات کاربر {username} دریافت شد")
                    return result
                else:
                    text = await response.text()
                    print(f"❌ خطا در دریافت اطلاعات کاربر: {response.status} - {text}")
                    return None
    except Exception as e:
        print(f"❌ خطا در get_user_info_by_username: {e}")
        return None


async def get_user_usage_by_username(username: str):
    """
    دریافت آمار مصرف کاربر از پنل با نام کاربری
    
    :param username: نام کاربری در پنل
    :return: دیکشنری آمار مصرف یا None
    """
    if not PANEL_TOKEN:
        print("❌ PANEL_TOKEN تنظیم نشده است!")
        return None
    
    headers = {
        "Authorization": f"Bearer {PANEL_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{PANEL_URL}/api/user/{username}/usage",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    import json
                    text = await response.text()
                    result = json.loads(text)
                    print(f"✅ آمار مصرف کاربر {username} دریافت شد")
                    return result
                else:
                    text = await response.text()
                    print(f"❌ خطا در دریافت آمار مصرف: {response.status} - {text}")
                    return None
    except Exception as e:
        print(f"❌ خطا در get_user_usage_by_username: {e}")
        return None


async def get_user_subscription_by_username(username: str, client_type: str = "vless"):
    """
    دریافت لینک اشتراک کاربر از پنل با نام کاربری
    
    :param username: نام کاربری در پنل
    :param client_type: نوع کلاینت (vless, vmess, etc)
    :return: لینک اشتراک یا None
    """
    if not PANEL_TOKEN:
        print("❌ PANEL_TOKEN تنظیم نشده است!")
        return None
    
    headers = {
        "Authorization": f"Bearer {PANEL_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{PANEL_URL}/sub/{username}/{client_type}",
                headers=headers,
                ssl=False
            ) as response:
                if response.status == 200:
                    text = await response.text()
                    print(f"✅ لینک اشتراک کاربر {username} دریافت شد")
                    return text.strip()
                else:
                    text = await response.text()
                    print(f"❌ خطا در دریافت لینک اشتراک: {response.status} - {text}")
                    return None
    except Exception as e:
        print(f"❌ خطا در get_user_subscription_by_username: {e}")
        return None





    



def format_bytes(bytes_value: int) -> str:
    """تبدیل بایت به فرمت خوانا (GB, MB, ...)"""
    if not bytes_value or bytes_value <= 0:
        return "0 GB"
    
    gb = bytes_value / (1024 * 1024 * 1024)
    if gb >= 1:
        return f"{gb:.2f} GB"
    
    mb = bytes_value / (1024 * 1024)
    if mb >= 1:
        return f"{mb:.2f} MB"
    
    kb = bytes_value / 1024
    if kb >= 1:
        return f"{kb:.2f} KB"
    
    return f"{bytes_value} B"


async def update_user_subscription_info_from_panel(sub_id: int, panel_username: str):
    """
    بروزرسانی اطلاعات اشتراک در دیتابیس با اطلاعات دریافتی از پنل
    
    :param sub_id: آیدی اشتراک در دیتابیس محلی
    :param panel_username: نام کاربری در پنل پاسارگارد
    """
    info = await get_user_subscription_info(panel_username)
    if not info:
        return False
    
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE user_subscriptions 
            SET total_data = %s, used_data = %s, expiry_date = %s, status = %s
            WHERE id = %s
        """, (
            info.get('total_data', 'نامشخص'),
            info.get('used_data', '0 GB'),
            info.get('expiry_date', 'نامشخص'),
            info.get('status', 'active'),
            sub_id
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"❌ خطا در بروزرسانی اشتراک: {e}")
        return False
    finally:
        conn.close()


async def get_user_subscription_info_by_sub_id(sub_id: int, panel_username: str):
    """
    دریافت اطلاعات اشتراک با آیدی (با اولویت پنل)
    
    :param sub_id: آیدی اشتراک در دیتابیس
    :param panel_username: نام کاربری در پنل
    :return: دیکشنری اطلاعات اشتراک
    """
    # ابتدا از پنل دریافت کن
    info = await get_user_subscription_info(panel_username)
    
    if info and info.get('subscription_id'):
        # اطلاعات از پنل دریافت شد
        return info
    else:
        # fallback به روش قبلی (لینک ساب)
        conn = connect_data_users()
        cursor = conn.cursor()
        cursor.execute("SELECT sub_link FROM user_subscriptions WHERE id = %s", (sub_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0]:
            return await extract_subscription_info(row[0])
        return None





# ==============================================================================================================================================
#
#                                   توابع اشتراک‌های خریداری شده کاربران
#
# ==============================================================================================================================================
def get_user_subscriptions_count(user_id: int) -> int:
    """تعداد کل اشتراک‌های خریداری شده کاربر (برای شمارنده)"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count




def add_user_subscription(user_id, username, panel, size, sub_link, config, price, expiry_days=None, total_data=None, user_type='normal', panel_username=None):
    """افزودن اشتراک خریداری شده با اطلاعات کامل"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        from datetime import datetime, timedelta
        import jdatetime
        import pytz
        
        TEHRAN_TZ = pytz.timezone('Asia/Tehran')
        now = datetime.now(TEHRAN_TZ)
        jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
        
        purchase_date = jalali_now.strftime('%Y-%m-%d %H:%M:%S')
        expiry = now + timedelta(days=expiry_days)
        jalali_expiry = jdatetime.datetime.fromgregorian(datetime=expiry)
        expiry_date = jalali_expiry.strftime('%Y-%m-%d %H:%M:%S')
        
        # تولید نام خودکار برای اشتراک
        sub_name = generate_subscription_name(user_id, username)
        
        # تعیین حجم کل
        if total_data is None:
            size_to_gb = {
                '1gig': 1, '2gig': 2, '3gig': 3, '4gig': 4, '5gig': 5,
                '10gig': 10, '30gig': 30, '60gig': 60, '100gig': 100, '200gig': 200
            }
            total_gb = size_to_gb.get(size, 0)
            total_data = f"{total_gb} GB" if total_gb > 0 else "نامشخص"
        
        # درج با panel_username
        cursor.execute("""
            INSERT INTO user_subscriptions (
                user_id, username, name, panel, size, sub_link, config, price, 
                purchase_date, expiry_date, total_data, used_data, status, user_type, panel_username
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id, username, sub_name, panel, size, sub_link, config, price, 
            purchase_date, expiry_date, total_data, "0 GB", 'active', user_type, panel_username
        ))
        
        conn.commit()
        return True, sub_name
        
    except Exception as e:
        print(f"❌ خطا در add_user_subscription: {e}")
        return False, None
    finally:
        conn.close()

def get_active_user_sub(user_id):
    """دریافت اشتراک‌های فعال کاربر"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    import jdatetime
    import pytz
    from datetime import datetime
    
    TEHRAN_TZ = pytz.timezone('Asia/Tehran')
    now = datetime.now(TEHRAN_TZ)
    jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
    now_str = jalali_now.strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute("""
        SELECT id, panel, size, sub_link, price, purchase_date, expiry_date, panel_username
        FROM user_subscriptions 
        WHERE user_id = %s AND status = 'active' AND expiry_date > %s
        ORDER BY expiry_date ASC
    """, (user_id, now_str))
    rows = cursor.fetchall()
    conn.close()
    
    subscriptions = []
    for row in rows:
        subscriptions.append({
            'id': row[0],
            'panel': row[1],
            'size': row[2],
            'sub_link': row[3],
            'price': row[4],
            'purchase_date': row[5],
            'expiry_date': row[6],
            'panel_username': row[7]  # ✅ اصلاح شد
        })
    return subscriptions

def check_expired_subscriptions():
    """بررسی و غیرفعال کردن اشتراک‌های منقضی شده"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    import jdatetime
    import pytz
    from datetime import datetime
    
    TEHRAN_TZ = pytz.timezone('Asia/Tehran')
    now = datetime.now(TEHRAN_TZ)
    jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
    now_str = jalali_now.strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute("""
        UPDATE user_subscriptions 
        SET status = 'expired' 
        WHERE status = 'active' AND expiry_date < %s
    """, (now_str,))
    conn.commit()
    conn.close()

# ==================================================== تابع تولید نام خودکار =======================================================================
def is_subscription_name_duplicate(user_id, name, exclude_id=None):
    """بررسی می‌کند که آیا کاربر قبلاً اشتراکی با این نام دارد"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    if exclude_id:
        cursor.execute("""
            SELECT COUNT(*) FROM user_subscriptions 
            WHERE user_id = %s AND name = %s AND id != %s
        """, (user_id, name, exclude_id))
    else:
        cursor.execute("""
            SELECT COUNT(*) FROM user_subscriptions 
            WHERE user_id = %s AND name = %s
        """, (user_id, name))
    
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def generate_subscription_name(user_id, username):
    """تولید نام خودکار منحصر به فرد برای اشتراک جدید"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    # شمارش تعداد اشتراک‌های قبلی کاربر
    cursor.execute("SELECT COUNT(*) FROM user_subscriptions WHERE user_id = %s", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    
    # اگر نام کاربری وجود دارد از آن استفاده کن
    if username:
        clean_username = username.replace('@', '')
        base_name = f"{clean_username}"
    else:
        base_name = f"user_{user_id}"
    
    # پیدا کردن یک نام یکتا
    counter = 1
    while True:
        name = f"{base_name}-{counter}"
        if not is_subscription_name_duplicate(user_id, name):
            return name
        counter += 1


def is_subscription_name_duplicate(user_id, name, exclude_id=None):
    """بررسی می‌کند که آیا کاربر قبلاً اشتراکی با این نام دارد"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    if exclude_id:
        cursor.execute("""
            SELECT COUNT(*) FROM user_subscriptions 
            WHERE user_id = %s AND name = %s AND id != %s
        """, (user_id, name, exclude_id))
    else:
        cursor.execute("""
            SELECT COUNT(*) FROM user_subscriptions 
            WHERE user_id = %s AND name = %s
        """, (user_id, name))
    
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def add_user_subscription(user_id, username, panel, size, sub_link, config, price, expiry_days=30, total_data=None, user_type='normal', panel_username=None):
    """افزودن اشتراک خریداری شده با اطلاعات کامل"""
    conn = connect_data_users()
    cursor = conn.cursor()
    try:
        from datetime import datetime, timedelta
        import jdatetime
        import pytz
        
        TEHRAN_TZ = pytz.timezone('Asia/Tehran')
        now = datetime.now(TEHRAN_TZ)
        jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
        
        purchase_date = jalali_now.strftime('%Y-%m-%d %H:%M:%S')
        expiry = now + timedelta(days=expiry_days)
        jalali_expiry = jdatetime.datetime.fromgregorian(datetime=expiry)
        expiry_date = jalali_expiry.strftime('%Y-%m-%d %H:%M:%S')
        
        # تولید نام خودکار برای اشتراک
        sub_name = generate_subscription_name(user_id, username)
        
        # تعیین حجم کل بر اساس سایز اشتراک
        if total_data is None:
            size_to_gb = {
                '1gig': 1, '2gig': 2, '3gig': 3, '4gig': 4, '5gig': 5,
                '10gig': 10, '30gig': 30, '60gig': 60, '100gig': 100, '200gig': 200
            }
            total_gb = size_to_gb.get(size, 0)
            total_data = f"{total_gb} GB" if total_gb > 0 else "نامشخص"
        
        # ✅ درج با 15 فیلد (مطابق با ساختار جدول)
        cursor.execute("""
            INSERT INTO user_subscriptions (
                user_id, username, name, panel, size, sub_link, config, price, 
                purchase_date, expiry_date, total_data, used_data, status, user_type, panel_username
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id, username, sub_name, panel, size, sub_link, config, price, 
            purchase_date, expiry_date, total_data, "0 GB", 'active', user_type, panel_username
        ))
        
        conn.commit()
        return True, sub_name
        
    except psycopg2.OperationalError as e:
        # اگر ستون panel_username وجود نداشت، بدون اون درج کن
        print(f"⚠️ خطا در درج با panel_username: {e}")
        try:
            cursor.execute("""
                INSERT INTO user_subscriptions (
                    user_id, username, name, panel, size, sub_link, config, price, 
                    purchase_date, expiry_date, total_data, used_data, status, user_type
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                user_id, username, sub_name, panel, size, sub_link, config, price, 
                purchase_date, expiry_date, total_data, "0 GB", 'active', user_type
            ))
            conn.commit()
            return True, sub_name
        except Exception as e2:
            print(f"❌ خطا در add_user_subscription: {e2}")
            return False, None
            
    except Exception as e:
        print(f"❌ خطا در add_user_subscription: {e}")
        return False, None
    finally:
        conn.close()

def get_all_user_subscriptions(user_id):
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, panel, size, sub_link, price, purchase_date, expiry_date, status, panel_username
        FROM user_subscriptions WHERE user_id = %s ORDER BY id DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    subscriptions = []
    for row in rows:
        subscriptions.append({
            'id': row[0], 'name': row[1] or f"سرویس-{row[0]}", 'panel': row[2],
            'size': row[3], 'sub_link': row[4], 'price': row[5], 'purchase_date': row[6],
            'expiry_date': row[7], 'status': row[8], 'panel_username': row[9]
        })
    return subscriptions


def get_user_subscriptions(user_id):
    """دریافت لیست اشتراک‌های خریداری شده توسط کاربر با نام"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, panel, size, sub_link, price, purchase_date, expiry_date, status, panel_username
        FROM user_subscriptions 
        WHERE user_id = %s 
        ORDER BY purchase_date DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    subscriptions = []
    for row in rows:
        subscriptions.append({
            'id': row[0],
            'name': row[1] or f"سرویس {row[3]}",
            'panel': row[2],
            'size': row[3],
            'sub_link': row[4],
            'price': row[5],
            'purchase_date': row[6],
            'expiry_date': row[7],
            'status': row[8],
            'panel_username': row[9] if len(row) > 9 else None  # ✅ اصلاح شد
        })
    return subscriptions

def get_active_user_subscriptions(user_id):
    """دریافت اشتراک‌های فعال کاربر با اطلاعات کامل"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    import jdatetime
    import pytz
    from datetime import datetime
    
    TEHRAN_TZ = pytz.timezone('Asia/Tehran')
    now = datetime.now(TEHRAN_TZ)
    jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
    now_str = jalali_now.strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute("""
        SELECT id, name, panel, size, sub_link, config, price, purchase_date, expiry_date, 
               COALESCE(total_data, 'نامشخص') as total_data, 
               COALESCE(used_data, '0 GB') as used_data,
               panel_username
        FROM user_subscriptions 
        WHERE user_id = %s AND status = 'active' AND expiry_date > %s
        ORDER BY expiry_date ASC
    """, (user_id, now_str))
    rows = cursor.fetchall()
    conn.close()
    
    subscriptions = []
    for row in rows:
        subscriptions.append({
            'id': row[0],
            'name': row[1] or f"سرویس-{row[0]}",  # ✅ اینجا اسم رو میخونه
            'panel': row[2],
            'size': row[3],
            'sub_link': row[4],
            'config': row[5] or "",
            'price': row[6],
            'purchase_date': row[7],
            'expiry_date': row[8],
            'total_data': row[9] if row[9] else "نامشخص",
            'used_data': row[10] if row[10] else "0 GB",
            'panel_username': row[11] if len(row) > 11 else None
        })
    return subscriptions


def rename_subscription(sub_id, new_name):
    """تغییر نام اشتراک با بررسی عدم تکراری بودن"""
    conn = connect_data_users()
    cursor = conn.cursor()
    
    # دریافت user_id اشتراک
    cursor.execute("SELECT user_id FROM user_subscriptions WHERE id = %s", (sub_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return False, "اشتراک یافت نشد"
    
    user_id = row[0]
    
    # بررسی تکراری نبودن نام
    if is_subscription_name_duplicate(user_id, new_name, sub_id):
        conn.close()
        return False, "این نام قبلاً توسط یکی از اشتراک‌های شما استفاده شده است"
    
    # بررسی طول نام
    if len(new_name) < 3 or len(new_name) > 30:
        conn.close()
        return False, "نام باید بین 3 تا 30 کاراکتر باشد"
    
    # تغییر نام
    cursor.execute("UPDATE user_subscriptions SET name = %s WHERE id = %s", (new_name, sub_id))
    conn.commit()
    conn.close()
    return True, "نام با موفقیت تغییر یافت"


def get_subscription_config(panel, size, sub_link):
    """دریافت کانفیگ اشتراک از دیتابیس بر اساس پنل، حجم و لینک"""
    conn = connect_data_services()
    cursor = conn.cursor()
    
    config = ""
    try:
        if panel == 1:
            if size == "1gig":
                cursor.execute("SELECT config FROM panel1_sub_1GIG WHERE sub = %s", (sub_link,))
            elif size == "2gig":
                cursor.execute("SELECT config FROM panel1_sub_2GIG WHERE sub = %s", (sub_link,))
            elif size == "3gig":
                cursor.execute("SELECT config FROM panel1_sub_3GIG WHERE sub = %s", (sub_link,))
            elif size == "4gig":
                cursor.execute("SELECT config FROM panel1_sub_4GIG WHERE sub = %s", (sub_link,))
            elif size == "5gig":
                cursor.execute("SELECT config FROM panel1_sub_5GIG WHERE sub = %s", (sub_link,))
            elif size == "10gig":
                cursor.execute("SELECT config FROM panel1_sub_10GIG WHERE sub = %s", (sub_link,))
        
        row = cursor.fetchone()
        if row:
            config = row[0]
    except Exception as e:
        print(f"Error in get_subscription_config: {e}")
    finally:
        conn.close()
    
    return config


def get_subscription_by_id(sub_id):
    """دریافت اطلاعات اشتراک با آیدی"""
    conn = connect_data_users()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_id, name, panel, size, sub_link, price, purchase_date, expiry_date, status 
        FROM user_subscriptions WHERE id = %s
    """, (sub_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row[0],
            'user_id': row[1],
            'name': row[2],
            'panel': row[3],
            'size': row[4],
            'sub_link': row[5],
            'price': row[6],
            'purchase_date': row[7],
            'expiry_date': row[8],
            'status': row[9]
        }
    return None

def calculate_remaining(total: str, used: str) -> str:
    """
    محاسبه حجم باقی مانده از دو رشته مثل '7.00GB' و '4.71GB'
    """
    if not total or not used:
        return "نامشخص"
    
    if total == "نامشخص" or used == "نامشخص":
        return "نامشخص"
    
    try:
        total_match = re.search(r'([\d\.]+)\s*(GB|MB|TB)', str(total), re.IGNORECASE)
        used_match = re.search(r'([\d\.]+)\s*(GB|MB|TB)', str(used), re.IGNORECASE)
        
        if not total_match or not used_match:
            return "نامشخص"
        
        total_num = float(total_match.group(1))
        used_num = float(used_match.group(1))
        unit = total_match.group(2).upper()
        
        remaining = total_num - used_num
        
        if remaining < 0:
            remaining = 0
        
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


async def extract_subscription_info(sub_link):
    """
    استخراج اطلاعات از لینک ساب (پنل 3x-ui با داده در script)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(sub_link, timeout=15, headers=headers, allow_redirects=True) as response:
                content = await response.text()
                
                print(f"📡 وضعیت پاسخ: {response.status}")
                print(f"📡 طول محتوا: {len(content)} کاراکتر")
                
                info = {
                    'config_links': [],
                    'subscription_id': None,
                    'status': 'active',
                    'status_text': 'فعال',
                    'total_data': None,
                    'used_data': None,
                    'remaining_data': None,
                    'download': None,
                    'upload': None,
                    'expiry_date': None,
                    'last_online': None,
                }
                
                # ✅ استخراج از __SUB_PAGE_DATA__
                import re
                import json
                
                # پیدا کردن آبجکت __SUB_PAGE_DATA__
                match = re.search(r'window\.__SUB_PAGE_DATA__\s*=\s*({.*?});', content, re.DOTALL)
                
                if match:
                    data_str = match.group(1)
                    try:
                        data = json.loads(data_str)
                        
                        print(f"✅ داده استخراج شد!")
                        
                        info['subscription_id'] = data.get('sId')
                        info['total_data'] = data.get('total')
                        info['used_data'] = data.get('used')
                        info['remaining_data'] = data.get('remained')
                        info['download'] = data.get('download')
                        info['upload'] = data.get('upload')
                        info['status'] = 'active' if data.get('enabled') else 'inactive'
                        info['status_text'] = 'فعال' if data.get('enabled') else 'غیرفعال'
                        
                        # تاریخ انقضا (Unix timestamp)
                        expire = data.get('expire')
                        if expire and expire > 0:
                            from datetime import datetime
                            import jdatetime
                            expire_date = datetime.fromtimestamp(expire)
                            jalali_expire = jdatetime.datetime.fromgregorian(datetime=expire_date)
                            info['expiry_date'] = jalali_expire.strftime('%Y-%m-%d')
                        
                        # لینک‌های کانفیگ
                        links = data.get('links', [])
                        if links:
                            # links ممکن است یک لیست از رشته‌ها باشد
                            all_links = '\n'.join(links) if isinstance(links, list) else links
                            vless_links = re.findall(r'vless://[^\s\n]+', all_links)
                            info['config_links'] = vless_links
                            print(f"✅ تعداد کانفیگ‌ها: {len(vless_links)}")
                        
                    except json.JSONDecodeError as e:
                        print(f"❌ خطا در parse JSON: {e}")
                else:
                    # اگر __SUB_PAGE_DATA__ پیدا نشد، از روش قبلی استفاده کن
                    print("⚠️ __SUB_PAGE_DATA__ پیدا نشد، استفاده از روش معمولی")
                    
                    # استخراج از template
                    soup = BeautifulSoup(content, 'html.parser')
                    template = soup.find('template', id='subscription-data')
                    if template:
                        info['total_data'] = template.get('data-total')
                        info['used_data'] = template.get('data-used')
                        info['remaining_data'] = template.get('data-remained')
                    
                    # استخراج از textarea
                    textarea = soup.find('textarea', id='subscription-links')
                    if textarea:
                        links_text = textarea.get_text()
                        vless_links = re.findall(r'vless://[^\s\n]+', links_text)
                        info['config_links'] = vless_links
                
                # اگر config_links خالی است، از محتوای کلی استفاده کن
                if not info['config_links']:
                    vless_links = re.findall(r'vless://[^\s"\']+', content)
                    info['config_links'] = vless_links
                    print(f"✅ (fallback) کانفیگ‌ها: {len(vless_links)}")
                
                return info
                
    except Exception as e:
        print(f"❌ خطا در extract_subscription_info: {e}")
        import traceback
        traceback.print_exc()
        return None


async def extract_from_3xui_api(panel_url, client_id):
    """
    استخراج اطلاعات از API پنل 3x-ui
    """
    try:
        async with aiohttp.ClientSession() as session:
            info_url = f"{panel_url}/panel/api/inbounds/getClientTraffic/{client_id}"
            async with session.get(info_url) as response:
                data = await response.json()
                
                info = {
                    'config_link': None,
                    'expiry_date': data.get('expiryTime'),
                    'total_data': data.get('total'),
                    'used_data': data.get('up') + data.get('down'),
                    'remaining_data': data.get('total') - (data.get('up') + data.get('down')),
                    'status': 'active' if data.get('enable') else 'expired',
                    'qr_code': None
                }
                return info
    except:
        return None


async def get_subscription_details(sub_link):
    """دریافت اطلاعات اشتراک با مدیریت خطا"""
    try:
        info = await extract_subscription_info(sub_link)
        if info:
            return info
        else:
            return {
                'config_link': None,
                'expiry_date': 'نامشخص',
                'total_data': 'نامشخص',
                'used_data': 'نامشخص',
                'remaining_data': 'نامشخص',
                'status': 'unknown',
                'qr_code': None
            }
    except:
        return {
            'config_link': None,
            'expiry_date': 'خطا در دریافت',
            'total_data': 'خطا در دریافت',
            'used_data': 'خطا در دریافت',
            'remaining_data': 'خطا در دریافت',
            'status': 'error',
            'qr_code': None
        }


print("✅ query2.py بارگذاری شد")

# ==============================================================================================================================================
#
#                                   توابع تایم و زمان تهران (ذخیره شمسی)
#
# ==============================================================================================================================================

TEHRAN_TZ = pytz.timezone('Asia/Tehran')

# ==============================================================================================================================================
# توابع تایم و زمان تهران
# ==============================================================================================================================================

def get_tehran_jalali_date():
    """دریافت تاریخ فعلی بدون ساعت به فرمت روز-ماه-سال"""
    now = datetime.now(TEHRAN_TZ)
    jalali_now = jdatetime.datetime.fromgregorian(datetime=now)
    return f"{jalali_now.day:02d}-{jalali_now.month:02d}-{jalali_now.year}"

def get_tehran_timestamp():
    """دریافت timestamp زمان تهران"""
    return int(datetime.now(TEHRAN_TZ).timestamp())

def timestamp_to_jalali(timestamp):
    """تبدیل timestamp به تاریخ شمسی"""
    if not timestamp:
        return "نامشخص"
    dt = datetime.fromtimestamp(timestamp)
    jalali = jdatetime.datetime.fromgregorian(datetime=dt)
    return f"{jalali.year}/{jalali.month}/{jalali.day} - {jalali.hour:02d}:{jalali.minute:02d}"

def timestamp_to_jalali_date(timestamp):
    """تبدیل timestamp به تاریخ شمسی (بدون ساعت)"""
    if not timestamp:
        return "نامشخص"
    dt = datetime.fromtimestamp(timestamp)
    jalali = jdatetime.datetime.fromgregorian(datetime=dt)
    return f"{jalali.year}/{jalali.month}/{jalali.day}"

def reverse_date(date_str):
    """تبدیل تاریخ از فرمت سال-ماه-روز به روز-ماه-سال"""
    if not date_str or date_str == "نامشخص":
        return "نامشخص"
    
    time_part = ""
    if ' ' in date_str:
        date_part, time_part = date_str.split(' ', 1)
    else:
        date_part = date_str
    
    if '-' in date_part:
        parts = date_part.split('-')
        if len(parts) == 3 and len(parts[0]) == 4 and parts[0].isdigit():
            new_date = f"{parts[2]}-{parts[1]}-{parts[0]}"
        else:
            new_date = date_part
    else:
        new_date = date_part
    
    if time_part:
        return f"{new_date} {time_part}"
    return new_date


    


print("✅ query3.py بارگذاری شد")
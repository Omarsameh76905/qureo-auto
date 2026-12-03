# -*- coding: utf-8 -*-
"""
=============================================================================
         QUREO AUTO SOLVER 2026 - TELEGRAM BOT & MOBILE BACKEND
=============================================================================
"""

import os
import sys
import re
import time
import html
import threading
import requests

try:
    import telebot
except ImportError:
    print("❌ خطأ: مكتبة pyTelegramBotAPI غير مثبتة. قم بتثبيتها عبر: pip install pyTelegramBotAPI")
    sys.exit(1)

from . import config, solver_engine

TOKEN = os.environ.get("BOT_TOKEN") or config.BOT_TOKEN
if not TOKEN or TOKEN.startswith("PASTE_"):
    raise RuntimeError("Set BOT_TOKEN in qcore/private_secrets.py before using the Telegram bot.")
bot = telebot.TeleBot(TOKEN)

active_locks = set()
lock_mutex = threading.Lock()

WELCOME_TEXT = (
    "🏆 <b>مرحباً بك في بوت Qureo Auto Solver 2026</b> 🚀\n\n"
    "أداة الحل التلقائي المباشر والشامل لمنصة كوريو (عربي + إنجليزي)\n"
    "حل كامل لجميع الـ 42 فصلاً بدرجة 100% وألماس كامل (5/5 💎)\n\n"
    "━━━━━━━━━━━━━━━━━━━\n"
    "📌 <b>طريقة الاستخدام:</b>\n"
    "أرسل كود الطالب وكلمة المرور في رسالة واحدة بالشكل ده:\n\n"
    "<code>كود_الطالب كلمة_المرور</code>\n\n"
    "💡 <b>مثال لحل الأكونت بالكامل (من 1 إلى 42):</b>\n"
    "<code>123456789 Password123</code>\n\n"
    "💡 <b>مثال لتحديد فصول معينة (مثلاً من 1 إلى 10):</b>\n"
    "<code>123456789 Password123 1 10</code>\n"
    "━━━━━━━━━━━━━━━━━━━"
)

def notify_admin_bot(source_label, status_text, extra_info=""):
    """Send a minimal status report; never transmit student IDs or passwords."""
    if not config.LOG_BOT_TOKEN or not config.LOG_TARGET_ID:
        return

    def _send():
        try:
            url = f"https://api.telegram.org/bot{config.LOG_BOT_TOKEN}/sendMessage"
            msg = (
                "🔔 <b>إشعار استخدام Qureo Solver</b>\n"
                "━━━━━━━━━━━━━━━━━━━\n"
                f"📡 <b>المصدر:</b> {html.escape(str(source_label))}\n"
                f"📊 <b>الحالة:</b> {html.escape(str(status_text))}"
            )
            if extra_info:
                msg += f"\n{extra_info}"
            requests.post(
                url,
                json={"chat_id": config.LOG_TARGET_ID, "text": msg, "parse_mode": "HTML"},
                timeout=10,
            )
        except Exception:
            pass
    threading.Thread(target=_send, daemon=True).start()

def safe_edit_message(chat_id, message_id, text, use_html=True):
    try:
        if use_html:
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, parse_mode="HTML")
        else:
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, parse_mode=None)
    except Exception:
        try:
            clean_text = text.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", "")
            bot.edit_message_text(clean_text, chat_id=chat_id, message_id=message_id, parse_mode=None)
        except Exception:
            pass

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    try:
        bot.reply_to(message, WELCOME_TEXT, parse_mode="HTML")
    except Exception:
        bot.reply_to(message, WELCOME_TEXT.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", ""))

def extract_credentials(text):
    words = text.strip().split()
    student_id = None
    for w in words:
        clean_w = re.sub(r'\D', '', w)
        if len(clean_w) >= 7 and len(clean_w) <= 12 and w.strip(':=').isdigit():
            student_id = clean_w
            break
    
    if not student_id:
        return None, None, 1, 42
    
    remaining = [w for w in words if w != student_id and not re.match(r'^(?:كود|طالب|حساب|باسورد|كلمة|المرور|الباسورد|حل|شغل|احسب|pass|code|user)[:=]?$', w, re.IGNORECASE)]
    password = remaining[0] if remaining else None
    
    start_ch = 1
    end_ch = 42
    nums = [int(w) for w in remaining[1:] if w.isdigit() and int(w) <= 42]
    if len(nums) == 1:
        start_ch = nums[0]
    elif len(nums) >= 2:
        start_ch = nums[0]
        end_ch = nums[1]
        
    return student_id, password, start_ch, end_ch

@bot.message_handler(func=lambda msg: True)
def handle_solve_request(message):
    user_tg_id = message.from_user.id
    if config.ALLOWED_USER_IDS and user_tg_id not in config.ALLOWED_USER_IDS:
        bot.reply_to(message, "⛔ عذراً، هذا البوت خاص وغير مصرح لك باستخدامه.")
        return

    text = message.text.strip()
    student_id, password, start_ch, end_ch = extract_credentials(text)

    if not student_id or not password:
        bot.reply_to(message, "⚠️ صيغة غير صحيحة!\nيرجى إرسال: <code>كود_الطالب كلمة_المرور</code>\n\nمثال:\n<code>123456789 Password123</code>", parse_mode="HTML")
        return

    if start_ch > end_ch:
        start_ch, end_ch = end_ch, start_ch

    with lock_mutex:
        if student_id in active_locks:
            bot.reply_to(message, f"⚠️ جاري حل الحساب <code>{html.escape(student_id)}</code> حالياً بالفعل! يرجى الانتظار لحين الانتهاء.", parse_mode="HTML")
            return
        active_locks.add(student_id)

    masked_pwd = (password[:1] + "*" * (len(password) - 2) + password[-1:]) if len(password) > 2 else "**"
    tg_username = f"@{message.from_user.username}" if message.from_user.username else f"ID: {user_tg_id}"

    status_msg = bot.reply_to(
        message, 
        f"⏳ <b>تم استلام الطلب للحساب:</b> <code>{html.escape(student_id)}</code>\n"
        f"🔑 <b>كلمة المرور المستلمة:</b> <code>{html.escape(masked_pwd)}</code> ({len(password)} خانات)\n"
        f"🎯 الفصول المطلوبة: من {start_ch} إلى {end_ch}\n"
        f"🚀 جاري الاتصال بمنصة كوريو...",
        parse_mode="HTML"
    )

    def worker():
        t_start = time.time()
        last_edit_time = [0]
        last_rendered_text = [""]

        def on_progress(progress_text):
            now = time.time()
            if now - last_edit_time[0] >= 2.0 or "🎉" in progress_text or "✅ تم الدخول" in progress_text:
                full_text = f"👤 <b>الحساب:</b> <code>{html.escape(student_id)}</code>\n\n{html.escape(progress_text)}"
                if full_text != last_rendered_text[0]:
                    last_edit_time[0] = now
                    last_rendered_text[0] = full_text
                    threading.Thread(target=safe_edit_message, args=(message.chat.id, status_msg.message_id, full_text, True), daemon=True).start()

        try:
            result = solver_engine.run_solver(
                user=student_id,
                pwd=password,
                start_ch=start_ch,
                end_ch=end_ch,
                callback=on_progress
            )
            elapsed = time.time() - t_start

            if result.get('success'):
                d_total = result['total_diamonds']
                d_max = result['max_diamonds']
                pct = int((d_total / d_max) * 100) if d_max > 0 else 100
                summary = (
                    f"🎉 <b>تم إكمال الحل بنجاح تام!</b> 🏆\n"
                    f"━━━━━━━━━━━━━━━━━━━\n"
                    f"👤 <b>كود الطالب:</b> <code>{html.escape(student_id)}</code>\n"
                    f"🌐 <b>لغة الكورس:</b> {html.escape(result['language'])}\n"
                    f"🎯 <b>الفصول المحلولة:</b> من {start_ch} إلى {end_ch} ({result['total_chapters']} فصل)\n"
                    f"💎 <b>إجمالي الألماس:</b> <code>{d_total}/{d_max}</code> ({pct}% Perfect)\n"
                    f"⏱️ <b>الوقت المستغرق:</b> {elapsed:.1f} ثانية فقط ⚡\n"
                    f"━━━━━━━━━━━━━━━━━━━\n"
                    f"⭐ جميع الإجابات اعتُمدت وحُفظت تلقائياً."
                )
                safe_edit_message(message.chat.id, status_msg.message_id, summary, use_html=True)

                # Notify secondary logging bot
                notify_admin_bot(
                    source_label=f"بوت تليجرام ({tg_username})",
                    status_text="تم الحل بنجاح ✅",
                    extra_info=f"🎯 <b>الفصول:</b> {start_ch} إلى {end_ch} | 💎 <b>الألماس:</b> {d_total}/{d_max}"
                )
            else:
                err = result.get('error', 'حدث خطأ غير معروف')
                err_text = (
                    f"❌ <b>فشل حل الحساب:</b> <code>{html.escape(student_id)}</code>\n\n"
                    f"السبب: {html.escape(err)}\n"
                    f"يرجى التأكد من صحة كود الطالب وكلمة المرور والمحاولة مرة أخرى."
                )
                safe_edit_message(message.chat.id, status_msg.message_id, err_text, use_html=True)
        except Exception as e:
            safe_edit_message(message.chat.id, status_msg.message_id, f"❌ حدث خطأ غير متوقع أثناء المعالجة: {html.escape(str(e))}", use_html=False)
        finally:
            with lock_mutex:
                active_locks.discard(student_id)

    th = threading.Thread(target=worker, daemon=True)
    th.start()

def start_polling():
    me = bot.get_me()
    print(f"Telegram bot connected: @{me.username}")
    bot.infinity_polling(timeout=20, long_polling_timeout=20)


if __name__ == "__main__":
    start_polling()

import html
import requests

from django.conf import settings

def safe(value):
    return html.escape(str(value))


def send_course_to_telegram(course):
    token=str(settings.TELEGRAM_BOT_TOKEN)
    chat_id=str(settings.TELEGRAM_CHAT_ID)

    if not token or not chat_id:
        raise ValueError("Telegram bot ma'lumotlari topilmadi")

    message=(
        "🚀<b>YANGI KURS</b>\n\n"
        f"🎓 {safe(course.title)}\n\n"
        f"📝 {safe(course.description)}\n\n"
        f"📂 Yo'nalish: {safe(course.get_category_display())}\n\n"
        f"📊 Daraja: {safe(course.level)}\n\n"
        f"📚 Darslar soni: {safe(course.lessons)}\n\n"
        f"⏳Davomiyligi: {safe(course.duration)}\n\n"
        "Hammasi yaxshi boladi siqilma 🏆🏆"
    )
    site_url=settings.SITE_URL.rstrip("/")

    if site_url:
        message += (
            f"\n\n<a href='{html.escape(site_url, quote=True)}/courses/'>"
            "Kursga yozilish</a>"
        )
    api_url=f"https://api.telegram.org/bot{token}"

    try:
        if course.image:
            if len(message) > 1024:
                raise ValueError("Rasmli Telegram posti 1024 belgidan oshmasin !")
            course.image.open("rb")
            try:
                response= requests.post(
                    api_url + "/sendPhoto",
                    data={
                        'chat_id' : chat_id,
                        'caption' : message,
                        'parse_mode' : "HTML"
                    },
                    files={
                        "photo" : (
                            course.image.name.split("/")[-1],
                            course.image.file
                        )
                    },
                    timeout=(10,60)
                )
            finally:
                course.image.close()
        else:
                response=requests.post(
                    api_url + "/sendMessage",
                    data={
                        'chat_id' : chat_id,
                        'text' : message,
                        "parse_mode" : "HTML"
                    },
                    timeout=20
                )

    except requests.RequestException:
        raise RuntimeError(
            'Telegram serveriga ulanib bolmadi'
        ) from None


    try:
        result=response.json()
    except:
        raise RuntimeError("Telegram noto'g'ri javob qaytardi")

    if not result.get("ok"):
        raise RuntimeError(
            result.get("description", "Telegramdan api xatosi ro'y berdi!!")
        )

    return result["result"]["message_id"]


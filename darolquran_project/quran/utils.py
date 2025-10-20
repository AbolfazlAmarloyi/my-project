# quran/utils.py
import re

def clean_arabic_text(text):
    # حذف تمام اعراب (فتحه، ضمه، کسره، تنوین‌ها)
    text = re.sub(r'[\u064B-\u0652]', '', text)
    # حذف تشدید
    text = re.sub(r'[\u0651]', '', text)
    # حذف علائم وقف و تزئینی کوچک
    text = re.sub(r'[\u0610-\u061A]', '', text)
    # یکسان‌سازی انواع "الف" با الف عادی
    text = re.sub(r'[أإآٱ]', 'ا', text)
    # یکسان‌سازی "ة" با "ه"
    text = text.replace('ة', 'ه')
    # یکسان‌سازی "ی" و "ک" عربی با فارسی
    text = text.replace('ي', 'ی')
    text = text.replace('ك', 'ک')
    return text
import unicodedata
from django import template

register = template.Library()

@register.filter(name='clean_basmala')
def clean_basmala(value, surah_number):
    """
    A robust template filter that removes the prepended Basmala from the first ayah
    of any Surah except Al-Fatiha (1) and At-Tawbah (9), using Unicode Normalization.
    """
    # اگر ورودی معتبر نیست، همان را برمی‌گردانیم
    if value is None or surah_number is None:
        return value

    # فقط برای سوره‌هایی غیر از حمد (۱) و توبه (۹) این کار را انجام می‌دهیم
    if int(surah_number) not in [1, 9]:
        # رشته بسم الله صحیح که از دیباگ‌های قبلی پیدا کردیم
        basmala_to_remove = "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"
        
        # --- بخش کلیدی: یکسان‌سازی یونیکد ---
        # هر دو رشته را به یک فرم استاندارد تبدیل می‌کنیم تا مقایسه دقیق باشد
        normalized_basmala = unicodedata.normalize('NFC', basmala_to_remove)
        normalized_value = unicodedata.normalize('NFC', str(value).strip())

        if normalized_value.startswith(normalized_basmala):
            # برای حذف، از رشته اصلی (value) استفاده می‌کنیم تا خود متن دستکاری نشود
            # و با lstrip() هرگونه فاصله اضافی در ابتدا را حذف می‌کنیم
            return str(value).replace(basmala_to_remove, '', 1).lstrip()
    
    # در غیر این صورت (برای سوره ۱ و ۹ یا آیاتی که با بسم الله شروع نشده‌اند)
    # خود متن اصلی را بدون تغییر برمی‌گردانیم
    return value
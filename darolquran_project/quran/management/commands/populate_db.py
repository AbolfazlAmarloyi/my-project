# quran/management/commands/populate_quran.py (نسخه نهایی با تمام اصلاحات)

import json
from django.core.management.base import BaseCommand
from quran.models import Surah, Ayah
from quran.utils import clean_arabic_text

# دیکشنری ترتیب نزول سوره‌ها (بر اساس روایت معتبر ابن عباس)
REVELATION_ORDER_DATA = {
    96: 1, 68: 2, 73: 3, 74: 4, 1: 5, 111: 6, 81: 7, 87: 8, 92: 9, 89: 10,
    93: 11, 94: 12, 103: 13, 100: 14, 108: 15, 102: 16, 107: 17, 109: 18, 105: 19, 113: 20,
    114: 21, 112: 22, 53: 23, 80: 24, 97: 25, 91: 26, 85: 27, 95: 28, 106: 29, 101: 30,
    75: 31, 104: 32, 77: 33, 50: 34, 90: 35, 86: 36, 54: 37, 38: 38, 7: 39, 72: 40,
    36: 41, 25: 42, 35: 43, 19: 44, 20: 45, 56: 46, 26: 47, 27: 48, 28: 49, 17: 50,
    10: 51, 11: 52, 12: 53, 15: 54, 6: 55, 37: 56, 31: 57, 34: 58, 39: 59, 40: 60,
    41: 61, 42: 62, 43: 63, 44: 64, 45: 65, 46: 66, 51: 67, 88: 68, 18: 69, 16: 70,
    71: 71, 14: 72, 21: 73, 23: 74, 32: 75, 52: 76, 67: 77, 69: 78, 70: 79, 78: 80,
    79: 81, 82: 82, 84: 83, 30: 84, 29: 85, 83: 86, 2: 87, 8: 88, 3: 89, 33: 90,
    60: 91, 4: 92, 99: 93, 57: 94, 47: 95, 13: 96, 55: 97, 76: 98, 65: 99, 98: 100,
    59: 101, 24: 102, 22: 103, 63: 104, 58: 105, 49: 106, 66: 107, 64: 108, 61: 109, 62: 110,
    48: 111, 5: 112, 9: 113, 110: 114
}

# داده‌های شروع هر جزء (شماره آیه مطلق)
JUZ_STARTS = [
    1, 257, 402, 582, 762, 949, 1150, 1378, 1597, 1803, 2029, 2250, 2485,
    2674, 2876, 3177, 3370, 3564, 3734, 3975, 4153, 4326, 4521, 4706, 4902,
    5104, 5242, 5450, 5673, 5849
]

class Command(BaseCommand):
    help = 'Populates the database from JSON, adds revelation order, and calculates Juz number.'

    def handle(self, *args, **kwargs):
        file_path = 'quran.json'
        self.stdout.write(self.style.SUCCESS(f'Starting smart population from {file_path}...'))
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # پاک کردن داده‌های قدیمی قبل از ورود داده‌های جدید
            Surah.objects.all().delete()
            self.stdout.write(self.style.WARNING('Old Surah and Ayah data have been deleted.'))

            absolute_ayah_counter = 1
            current_juz = 1
            for surah_data in data:
                surah_number = surah_data.get('id')
                
                # پیدا کردن ترتیب نزول از دیکشنری بالا
                revelation_order = REVELATION_ORDER_DATA.get(surah_number)

                surah, created = Surah.objects.update_or_create(
                    number=surah_number,
                    defaults={
                        'name': surah_data.get('name'),
                        'name_clean': clean_arabic_text(surah_data.get('name', '')),
                        'translation_farsi': surah_data.get('transliteration', ''),
                        'revelation_place': (surah_data.get('type', '')).capitalize(),
                        'number_of_ayahs': surah_data.get('total_verses'),
                        'revelation_order': revelation_order
                    }
                )

                if created:
                    self.stdout.write(f"  > Creating Surah: {surah.name} | Revelation Order: {revelation_order}")

                for verse_data in surah_data.get('verses', []):
                    # محاسبه شماره جزء فعلی
                    if current_juz < 30 and absolute_ayah_counter >= JUZ_STARTS[current_juz]:
                        current_juz += 1
                        
                    Ayah.objects.create(
                        surah=surah,
                        number_in_surah=verse_data.get('id'),
                        text_arabic=verse_data.get('text'),
                        text_arabic_clean=clean_arabic_text(verse_data.get('text', '')),
                        number_absolute=absolute_ayah_counter,
                        juz_number=current_juz,  # ذخیره شماره جزء
                        text_farsi="[ترجمه در اینجا قرار می‌گیرد]"
                    )
                    absolute_ayah_counter += 1
            
            self.stdout.write(self.style.SUCCESS('\nDatabase population with Juz numbers completed successfully!'))

        except Exception as e:
            self.stderr.write(self.style.ERROR(f"An error occurred: {e}"))
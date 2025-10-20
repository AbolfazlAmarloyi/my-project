# quran/management/commands/reset_and_translate.py

import json
import requests
import time
from django.core.management.base import BaseCommand
from quran.models import Surah, Ayah
from quran.utils import clean_arabic_text

# --- داده‌های لازم برای اسکریپت ---
REVELATION_ORDER_DATA = {
    96: 1, 68: 2, 73: 3, 74: 4, 1: 5, 111: 6, 81: 7, 87: 8, 92: 9, 89: 10, 93: 11, 94: 12, 103: 13, 100: 14, 108: 15,
    102: 16, 107: 17, 109: 18, 105: 19, 113: 20, 114: 21, 112: 22, 53: 23, 80: 24, 97: 25, 91: 26, 85: 27, 95: 28, 106: 29,
    101: 30, 75: 31, 104: 32, 77: 33, 50: 34, 90: 35, 86: 36, 54: 37, 38: 38, 7: 39, 72: 40, 36: 41, 25: 42, 35: 43, 19: 44,
    20: 45, 56: 46, 26: 47, 27: 48, 28: 49, 17: 50, 10: 51, 11: 52, 12: 53, 15: 54, 6: 55, 37: 56, 31: 57, 34: 58, 39: 59,
    40: 60, 41: 61, 42: 62, 43: 63, 44: 64, 45: 65, 46: 66, 51: 67, 88: 68, 18: 69, 16: 70, 71: 71, 14: 72, 21: 73, 23: 74,
    32: 75, 52: 76, 67: 77, 69: 78, 70: 79, 78: 80, 79: 81, 82: 82, 84: 83, 30: 84, 29: 85, 83: 86, 2: 87, 8: 88, 3: 89,
    33: 90, 60: 91, 4: 92, 99: 93, 57: 94, 47: 95, 13: 96, 55: 97, 76: 98, 65: 99, 98: 100, 59: 101, 24: 102, 22: 103,
    63: 104, 58: 105, 49: 106, 66: 107, 64: 108, 61: 109, 62: 110, 48: 111, 5: 112, 9: 113, 110: 114
}

class Command(BaseCommand):
    help = 'Cleans, populates, and translates the entire Quran database in one go.'

    def handle(self, *args, **kwargs):
        # --- بخش اول: پاک‌سازی ---
        self.stdout.write(self.style.WARNING('--- Step 1: Deleting all existing Surah and Ayah data... ---'))
        Ayah.objects.all().delete()
        Surah.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('All old Quran data has been successfully deleted.'))

        # --- بخش دوم: ورود داده‌های اولیه ---
        self.stdout.write(self.style.NOTICE('\n--- Step 2: Populating database from quran.json... ---'))
        try:
            with open('quran.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for surah_data in data:
                surah_number = surah_data['id']
                revelation_order = REVELATION_ORDER_DATA.get(surah_number)
                
                surah, _ = Surah.objects.update_or_create(
                    number=surah_number,
                    defaults={
                        'name': surah_data['name'],
                        'name_clean': clean_arabic_text(surah_data['name']),
                        'translation_farsi': surah_data['transliteration'],
                        'revelation_place': surah_data['type'].capitalize(),
                        'number_of_ayahs': surah_data['total_verses'],
                        'revelation_order': revelation_order
                    }
                )
                for verse_data in surah_data['verses']:
                    Ayah.objects.create(
                        surah=surah,
                        number_in_surah=verse_data['id'],
                        text_arabic=verse_data['text'],
                        text_farsi="[Translation pending...]"
                    )
            self.stdout.write(self.style.SUCCESS('Initial data population completed.'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"An error occurred during population: {e}"))
            return

        # --- بخش سوم: ترجمه ---
        self.stdout.write(self.style.NOTICE('\n--- Step 3: Fetching Farsi translations... ---'))
        for surah_number in range(1, 115):
            self.stdout.write(f"\nProcessing Surah {surah_number}...")
            api_url = f"http://api.alquran.cloud/v1/surah/{surah_number}/fa.ansarian"
            try:
                response = requests.get(api_url, timeout=30)
                response.raise_for_status()
                api_data = response.json()
                api_ayahs = api_data['data']['ayahs']
                
                updated_count = 0
                for ayah_data in api_ayahs:
                    ayah_num = ayah_data['numberInSurah']
                    farsi_text = ayah_data['text']
                    updated_rows = Ayah.objects.filter(
                        surah__number=surah_number,
                        number_in_surah=ayah_num
                    ).update(text_farsi=farsi_text)
                    if updated_rows > 0:
                        updated_count += 1
                self.stdout.write(self.style.SUCCESS(f"  > Successfully updated {updated_count} Ayahs for Surah {surah_number}."))
            except requests.exceptions.RequestException as e:
                self.stderr.write(self.style.ERROR(f"  > Failed to fetch data for Surah {surah_number}: {e}"))
            
            time.sleep(1) # مکث کوتاه برای احترام به سرور API

        self.stdout.write(self.style.SUCCESS("\n--- Full Reset and Translation process finished! ---"))
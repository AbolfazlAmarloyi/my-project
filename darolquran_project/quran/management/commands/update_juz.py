# quran/management/commands/update_juz.py

from django.core.management.base import BaseCommand
from quran.models import Surah

# دیکشنری کامل و صحیح اطلاعات جزء برای هر سوره
SURAH_JUZ_DATA = {
    1: "1", 2: "1, 2, 3", 3: "3, 4", 4: "4, 5, 6", 5: "6, 7", 6: "7, 8",
    7: "8, 9", 8: "9, 10", 9: "10, 11", 10: "11", 11: "11, 12", 12: "12, 13",
    13: "13", 14: "13", 15: "14", 16: "14", 17: "15", 18: "15, 16", 19: "16",
    20: "16", 21: "17", 22: "17", 23: "18", 24: "18", 25: "18, 19", 26: "19",
    27: "19, 20", 28: "20", 29: "20, 21", 30: "21", 31: "21", 32: "21",
    33: "21, 22", 34: "22", 35: "22", 36: "22, 23", 37: "23", 38: "23",
    39: "23, 24", 40: "24", 41: "24, 25", 42: "25", 43: "25", 44: "25",
    45: "25", 46: "26", 47: "26", 48: "26", 49: "26", 50: "26", 51: "26, 27",
    52: "27", 53: "27", 54: "27", 55: "27", 56: "27", 57: "27", 58: "28",
    59: "28", 60: "28", 61: "28", 62: "28", 63: "28", 64: "28", 65: "28",
    66: "28", 67: "29", 68: "29", 69: "29", 70: "29", 71: "29", 72: "29",
    73: "29", 74: "29", 75: "29", 76: "29", 77: "29", 78: "30", 79: "30",
    80: "30", 81: "30", 82: "30", 83: "30", 84: "30", 85: "30", 86: "30",
    87: "30", 88: "30", 89: "30", 90: "30", 91: "30", 92: "30", 93: "30",
    94: "30", 95: "30", 96: "30", 97: "30", 98: "30", 99: "30", 100: "30",
    101: "30", 102: "30", 103: "30", 104: "30", 105: "30", 106: "30", 107: "30",
    108: "30", 109: "30", 110: "30", 111: "30", 112: "30", 113: "30", 114: "30"
}

class Command(BaseCommand):
    help = 'Updates existing Surah records with Juz information.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting to update Juz information for all Surahs...'))
        
        updated_count = 0
        for surah_number, juz_info in SURAH_JUZ_DATA.items():
            try:
                surah_to_update = Surah.objects.get(number=surah_number)
                surah_to_update.juz_info = juz_info
                surah_to_update.save()
                updated_count += 1
            except Surah.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"Surah with number {surah_number} not found. Skipping."))

        self.stdout.write(self.style.SUCCESS(f'Successfully updated Juz info for {updated_count} Surahs.'))
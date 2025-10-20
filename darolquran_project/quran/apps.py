from django.apps import AppConfig

class QuranConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'quran'

    def ready(self):
        # این متد باعث می‌شود سیگنال‌ها هنگام بارگذاری اپ، ثبت شوند
        import quran.signals

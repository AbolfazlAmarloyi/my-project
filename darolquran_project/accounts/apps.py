# accounts/apps.py (نسخه نهایی)

from django.apps import AppConfig

class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        pass # یا این متد را کاملا حذف کنید
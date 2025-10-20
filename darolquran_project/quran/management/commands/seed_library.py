# quran/management/commands/seed_library.py

from django.core.management.base import BaseCommand
from quran.models import BookCollection, Book

class Command(BaseCommand):
    help = 'Deletes all existing library data and seeds it with initial collections and books.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('پروسه شروع شد: در حال پاکسازی داده‌های قدیمی کتابخانه...'))
        
        # پاکسازی کامل داده‌های قبلی برای شروع تمیز
        Book.objects.all().delete()
        BookCollection.objects.all().delete()
        
        self.stdout.write(self.style.SUCCESS('داده‌های قدیمی با موفقیت پاک شدند.'))
        self.stdout.write(self.style.NOTICE('در حال اضافه کردن مجموعه‌های جدید...'))

        # --- داده‌های جدید برای اضافه شدن ---
        collections_data = [
            {
                'title': 'تفسیر نمونه',
                'description': 'یک دوره کامل تفسیر قرآن به زبان فارسی روان، اثر آیت‌الله ناصر مکارم شیرازی.',
                'books': [
                    {'title': 'جلد اول'},
                    {'title': 'جلد دوم'},
                    {'title': 'جلد سوم'},
                ]
            },
            {
                'title': 'مفاتیح الجنان',
                'description': 'مجموعه‌ای از ادعیه و زیارات گردآوری شده توسط شیخ عباس قمی.',
                'books': [
                    {'title': 'کتاب کامل'},
                ]
            },
            {
                'title': 'تاریخ قرآن',
                'description': 'کتابی جامع در مورد تاریخ جمع‌آوری و تدوین قرآن کریم.',
                'books': [
                    {'title': 'ویرایش سوم'},
                ]
            }
        ]

        # --- حلقه برای ساختن آبجکت‌ها در دیتابیس ---
        for collection_data in collections_data:
            # ساخت مجموعه اصلی
            collection = BookCollection.objects.create(
                title=collection_data['title'],
                description=collection_data['description']
            )
            self.stdout.write(f'  - مجموعه "{collection.title}" ساخته شد.')
            
            # ساخت کتاب‌های (جلدهای) مربوط به آن مجموعه
            for book_data in collection_data['books']:
                Book.objects.create(
                    collection=collection,
                    title=book_data['title']
                    # در اینجا می‌توانید فایل PDF تستی هم اضافه کنید اگر خواستید
                    # file='path/to/dummy.pdf' 
                )
                self.stdout.write(f'    - کتاب "{book_data["title"]}" به آن اضافه شد.')

        self.stdout.write(self.style.SUCCESS('عملیات با موفقیت به پایان رسید! کتابخانه شما اکنون داده دارد.'))
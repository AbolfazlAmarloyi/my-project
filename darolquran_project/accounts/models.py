# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'قرآن‌آموز'),
        ('teacher', 'استاد'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student', verbose_name="نقش")
    
    # ما از فیلدهای داخلی جنگو استفاده می‌کنیم، فقط مطمئن می‌شویم که verbose_name آنها فارسی است
    first_name = models.CharField("نام", max_length=150, blank=True)
    last_name = models.CharField("نام خانوادگی", max_length=150, blank=True)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
        
class Teacher(CustomUser):
    class Meta:
        proxy = True
        verbose_name = 'استاد'
        verbose_name_plural = 'اساتید'

# پراکسی مدل برای نمایش جداگانه قرآن‌آموزان
class Student(CustomUser):
    class Meta:
        proxy = True
        verbose_name = 'قرآن‌آموز'
        verbose_name_plural = 'قرآن‌آموزان'
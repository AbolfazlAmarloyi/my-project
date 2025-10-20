# darolquran_project/accounts/serializers.py

from rest_framework import serializers
from dj_rest_auth.registration.serializers import RegisterSerializer
from .models import CustomUser

class CustomRegisterSerializer(RegisterSerializer):
    # از فیلدهای پیش‌فرض کتابخانه یعنی 'password1' و 'password2' استفاده می‌کنیم
    password1 = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        label="Password"
    )
    password2 = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        label="Confirm Password"
    )

    def validate(self, data):
        # ولیدیشن پیش‌فرض را اجرا می‌کنیم
        super().validate(data)
        # سپس برابری رمزهای عبور را چک می‌کنیم
        if data['password1'] != data['password2']:
            raise serializers.ValidationError({'password1': 'رمزهای عبور با یکدیگر مطابقت ندارند.'})
        return data

class UserDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name')
        read_only_fields = ('email',)
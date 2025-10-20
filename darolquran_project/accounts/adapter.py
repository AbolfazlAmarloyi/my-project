# accounts/adapter.py

from allauth.account.adapter import DefaultAccountAdapter

class CustomAccountAdapter(DefaultAccountAdapter):

    def save_user(self, request, user, form, commit=True):
        """
        این متد را بازنویسی می‌کنیم تا مطمئن شویم رمز عبور به درستی
        از فیلدهای password یا password1 خوانده و ذخیره می‌شود.
        """
        data = form.cleaned_data
        
        user.username = data.get('username')
        user.email = data.get('email')
        
        # این خط کلیدی، رمز عبور را از هر دو فیلد محتمل می‌خواند
        password = data.get('password') or data.get('password1')
        
        if password:
            user.set_password(password)
        
        if commit:
            user.save()
            
        return user

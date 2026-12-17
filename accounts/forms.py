from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User

class RegisterForm(UserCreationForm):

    full_name = forms.CharField(
        label='ФИО',
        max_length=150,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'}
        ),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'you@example.com'}
        ),
    )
    phone = forms.CharField(
        label='Телефон',
        max_length=20,
        required=False,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '+7 (900) 000-00-00'}
        ),
    )

    class Meta:
        model = User
        fields = ('full_name', 'email', 'phone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update(
            {'class': 'form-control', 'placeholder': 'Минимум 8 символов'}
        )
        self.fields['password2'].widget.attrs.update(
            {'class': 'form-control', 'placeholder': 'Повторите пароль'}
        )

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует.')
        return email

    def clean_full_name(self):
        full_name = self.cleaned_data['full_name'].strip()
        if len(full_name.split()) < 2:
            raise forms.ValidationError(
                'Укажите имя и фамилию (минимум два слова).'
            )
        return full_name

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].lower()
        user.full_name = self.cleaned_data['full_name']
        user.phone = self.cleaned_data.get('phone', '')
        user.role = User.Role.CUSTOMER
        if commit:
            user.save()
        return user

class LoginForm(AuthenticationForm):

    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control',
                'autofocus': True,
                'placeholder': 'you@example.com',
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].widget.attrs.update(
            {'class': 'form-control', 'placeholder': 'Пароль'}
        )

class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ('full_name', 'phone', 'default_address')
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '+7 (900) 000-00-00'}
            ),
            'default_address': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Город, улица, дом, квартира',
                }
            ),
        }

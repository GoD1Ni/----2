from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LoginForm, ProfileForm, RegisterForm

def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, f'Добро пожаловать, {user.full_name}! Регистрация успешна.'
            )
            return redirect('catalog:product_list')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'С возвращением, {user.full_name}!')
                next_url = request.GET.get('next') or 'catalog:product_list'
                return redirect(next_url)
        messages.error(request, 'Неверный email или пароль.')
    else:
        form = LoginForm(request)

    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('catalog:product_list')

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные профиля обновлены.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    orders = request.user.orders.prefetch_related('items__product').all()

    return render(
        request,
        'accounts/profile.html',
        {'form': form, 'orders': orders},
    )


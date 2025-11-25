from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from .forms import RegisterForm

User = get_user_model()

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.role = 'customer'
            user.save()
            messages.success(request, 'Account created. Please login.')
            return redirect('accounts:login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.role == 'customer':
            login(request, user)
            return redirect('shop:home')
        messages.error(request, 'Invalid credentials or not a customer.')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('shop:home')

def admin_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.is_admin_panel_user():
            login(request, user)
            return redirect('adminpanel:dashboard')
        messages.error(request, 'Invalid admin credentials.')
    return render(request, 'accounts/admin_login.html')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm, RegisterForm, LoginForm

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'tasks/home.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to TaskManagement, {user.username}! Your account has been registered successfully.")
            return redirect('dashboard')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, 'tasks/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'tasks/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')

@login_required
def dashboard(request):
    tasks_query = Task.objects.filter(user=request.user)

    # Search functionality
    search_query = request.GET.get('search', '').strip()
    if search_query:
        tasks_query = tasks_query.filter(title__icontains=search_query)

    # Filter functionality
    status_filter = request.GET.get('status', 'All').strip()
    if status_filter in ['Pending', 'Completed']:
        tasks_query = tasks_query.filter(status=status_filter)

    # Get stats based on the user's total tasks (before search and filter for accurate KPI stats)
    user_tasks = Task.objects.filter(user=request.user)
    total_tasks_count = user_tasks.count()
    completed_tasks_count = user_tasks.filter(status='Completed').count()
    pending_tasks_count = user_tasks.filter(status='Pending').count()

    context = {
        'tasks': tasks_query,
        'search_query': search_query,
        'status_filter': status_filter,
        'total_count': total_tasks_count,
        'completed_count': completed_tasks_count,
        'pending_count': pending_tasks_count,
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, f"Task '{task.title}' created successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Failed to create task. Please check the details.")
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})

@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, f"Task '{task.title}' updated successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Failed to update task. Please check the details.")
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task', 'task': task})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f"Task '{title}' has been deleted.")
        return redirect('dashboard')
    # If a GET request is made, redirect back to dashboard
    return redirect('dashboard')

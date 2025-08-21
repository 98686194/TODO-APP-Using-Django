from django.shortcuts import render, redirect
from .models import Task
from django.contrib.auth.decorators import login_required

@login_required
def index(request):
    tasks = Task.objects.filter(user=request.user)
    return render(request, 'todo/index.html', {'tasks': tasks})

@login_required
def add_task(request):
    if request.method == 'POST':
        title = request.POST['title']
        Task.objects.create(user=request.user, title=title)
    return redirect('index')

@login_required
def delete_task(request, task_id):
    task = Task.objects.get(id=task_id, user=request.user)
    task.delete()
    return redirect('index')

@login_required
def toggle_task(request, task_id):
    task = Task.objects.get(id=task_id, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect('index')

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages

def register_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
        else:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('index')
    return render(request, 'todo/register.html')

def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'todo/login.html')

def logout_user(request):
    logout(request)
    return redirect('login')

from django.shortcuts import render

def home(request):
    return render(request, 'todo/home.html')

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

@login_required
def download_tasks_pdf(request):
    tasks = Task.objects.filter(user=request.user)

    # Create PDF in memory
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, height - 50, f"{request.user.username}'s To-Do List")

    # Write tasks
    p.setFont("Helvetica", 12)
    y = height - 100
    for task in tasks:
        status = "✔️ Done" if task.completed else "❌ Pending"
        p.drawString(50, y, f"- {task.title} [{status}]")
        y -= 20
        if y < 50:  # new page if content too long
            p.showPage()
            p.setFont("Helvetica", 12)
            y = height - 50

    p.save()
    buffer.seek(0)

    # Return response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="todo_list.pdf"'
    return response


from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .models import Task

def download_tasks_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="tasks.pdf"'

    p = canvas.Canvas(response)
    tasks = Task.objects.filter(user=request.user)

    y = 800
    p.setFont("Helvetica", 12)
    p.drawString(100, y, "Your To-Do List:")
    y -= 30

    for task in tasks:
        status = "✔ Done" if task.completed else "❌ Pending"
        p.drawString(100, y, f"{task.title} - {status}")
        y -= 20

    p.showPage()
    p.save()
    return response


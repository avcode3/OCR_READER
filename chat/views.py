from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
import json
import os
from ollama import Client
from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv

load_dotenv()

from django.contrib.auth.decorators import login_required
from .forms import UserRegistrationForm, FileUploadForm
from .models import UploadedFile

def signup_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'chat/signup.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'chat/login.html'

class CustomLogoutView(LogoutView):
    next_page = 'login'

@login_required
def dashboard_view(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.save(commit=False)
            uploaded_file.user = request.user
            uploaded_file.save()
            return redirect('dashboard')
    else:
        form = FileUploadForm()

    user_files = UploadedFile.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'chat/dashboard.html', {'form': form, 'files': user_files})

@ensure_csrf_cookie
@login_required
def chat_view(request, file_id):
    uploaded_file = get_object_or_404(UploadedFile, id=file_id, user=request.user)
    return render(request, 'chat/chat.html', {'file': uploaded_file})

@login_required
def ask_question(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            file_id = data.get('file_id')
            question = data.get('question')

            uploaded_file = get_object_or_404(UploadedFile, id=file_id, user=request.user)

            # Load PDF
            file_input = PyPDFLoader(uploaded_file.file.path)
            pages = file_input.load()
            file_content = "\n".join([page.page_content for page in pages])

            api_key = os.getenv('OLLAMA_KEY')
            client = Client(
                host='https://ollama.com',
                headers={'Authorization': f'Bearer {api_key}'} if api_key else {}
            )

            messages = [
                {
                    'role': 'user',
                    'content': f'From the given PDF content: {file_content}\n\nQuestion: {question}',
                },
            ]

            response_content = ""
            for part in client.chat('gpt-oss:120b-cloud', messages=messages, stream=True):
                response_content += part['message']['content']

            return JsonResponse({'answer': response_content})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=400)

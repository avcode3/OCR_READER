from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UploadedFile
import json
from unittest.mock import patch, MagicMock

class ChatAppTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword', email='test@example.com')

    def test_signup_view(self):
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)

        post_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpassword',
            'password_confirm': 'newpassword'
        }
        response = self.client.post(reverse('signup'), post_data)
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_and_dashboard_access(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

        login_success = self.client.login(username='testuser', password='testpassword')
        self.assertTrue(login_success)

        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    @patch('chat.views.PyPDFLoader')
    @patch('chat.views.Client')
    def test_ask_question_endpoint(self, mock_ollama_client_class, mock_pypdf_loader_class):
        self.client.login(username='testuser', password='testpassword')

        from django.core.files.uploadedfile import SimpleUploadedFile
        test_file = SimpleUploadedFile("test.pdf", b"file_content", content_type="application/pdf")
        uploaded_file = UploadedFile.objects.create(user=self.user, file=test_file, filename="test.pdf")

        # Mock PyPDFLoader
        mock_loader_instance = mock_pypdf_loader_class.return_value
        mock_page = MagicMock()
        mock_page.page_content = "Mocked PDF content"
        mock_loader_instance.load.return_value = [mock_page]

        # Mock Ollama Client
        mock_ollama_instance = mock_ollama_client_class.return_value
        mock_ollama_instance.chat.return_value = [
            {'message': {'content': 'Mocked answer '}},
            {'message': {'content': 'from Ollama.'}}
        ]

        payload = {
            'file_id': uploaded_file.id,
            'question': 'What is this?'
        }

        response = self.client.post(
            reverse('ask_question'),
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertIn('answer', response_data)
        self.assertEqual(response_data['answer'], 'Mocked answer from Ollama.')

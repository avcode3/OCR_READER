from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('chat/<int:file_id>/', views.chat_view, name='chat'),
    path('ask/', views.ask_question, name='ask_question'),
]

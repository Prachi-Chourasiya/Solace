from django.contrib import admin
from django.urls import path
from api import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Catch paths with or without api/ prefix
    path('signup/', views.api_signup, name='api_signup'),
    path('login/', views.api_login, name='api_login'),
    path('feedback/', views.api_feedback, name='api_feedback'),
    path('games/', views.api_games, name='api_games'),
    path('chat/', views.api_chat, name='api_chat'),

    path('api/signup/', views.api_signup, name='api_signup_alt'),
    path('api/login/', views.api_login, name='api_login_alt'),
    path('api/feedback/', views.api_feedback, name='api_feedback_alt'),
    path('api/games/', views.api_games, name='api_games_alt'),
    path('api/chat/', views.api_chat, name='api_chat_alt'),
]

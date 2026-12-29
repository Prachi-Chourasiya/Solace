from django.contrib import admin
from django.urls import re_path
from api import views

urlpatterns = [
    re_path(r'^admin/', admin.site.urls),
    
    # User Auth
    re_path(r'^(?:api/)?(?:user/)?signup/?$', views.api_signup, name='api_signup'),
    re_path(r'^(?:api/)?(?:user/)?login/?$', views.api_login, name='api_login'),
    
    # Chat / Lumos
    re_path(r'^(?:api/)?(?:user/)?(?:chat|lumos)/?$', views.api_chat, name='api_chat'),
    
    # Clinician / Admin Portal API endpoints
    re_path(r'^(?:api/)?(?:admin/)?(?:signup|register|clinician_signup|admin_signup)/?$', views.api_admin_signup, name='api_admin_signup'),
    re_path(r'^(?:api/)?(?:admin/)?(?:login|signin|clinician_login|admin_login)/?$', views.api_admin_login, name='api_admin_login'),
    
    # Feedback & Games
    re_path(r'^(?:api/)?(?:user/)?feedback/?$', views.api_feedback, name='api_feedback'),
    re_path(r'^(?:api/)?(?:user/)?games/?$', views.api_games, name='api_games'),

    # Patient Records (GET list & POST new patient)
    re_path(r'^(?:api/)?(?:admin/)?patients?(?:/add|/create|/new)?/?$', views.api_patients, name='api_patients'),
]

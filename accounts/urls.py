from django.urls import path, include
from .views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('login/', login_page, name='login'),
    path('register/', register, name='register'),
    path('logout/', logout_page, name='logout'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# project-level urls.py

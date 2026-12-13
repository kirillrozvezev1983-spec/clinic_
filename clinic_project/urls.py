import os

from django.contrib import admin
from django.urls import path, include
from dotenv import load_dotenv

load_dotenv()

urlpatterns = [
    path(os.getenv('SECRET_ADMIN_URL', 'admin/'), admin.site.urls),
    path('api/v1/', include('clinic.urls')),
]

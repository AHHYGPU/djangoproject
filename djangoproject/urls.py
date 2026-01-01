from xml.etree.ElementInclude import include

from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import HttpResponse
from django.db import connection
from user import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', include('login.urls')),
    path('user/', include('user.urls'), name='user'),
    path('article/', include('article.urls')),
    path('navigation/', include('navigation.urls')),
    path('aids/', include('aids.urls')),
]+ static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)

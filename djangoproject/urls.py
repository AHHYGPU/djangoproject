from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", include("login.urls")),
    path("user/", include("user.urls"), name="user"),
    path("article/", include("article.urls")),
    path("navigation/", include("navigation.urls")),
    path("aids/", include("aids.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

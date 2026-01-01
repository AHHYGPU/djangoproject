from django.urls import path
from .views import GetAiAPIView, TranslateAPIView, TranslateStreamView

app_name = 'aids'

urlpatterns = [
    path('get', GetAiAPIView.as_view(), name='getAiAPIView'),
    path("translate", TranslateAPIView.as_view(), name="translate"),
    path('translate_stream', TranslateStreamView.as_view(), name="translate_stream"),
]

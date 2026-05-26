from django.urls import path
from .views import *

app_name = 'article'

urlpatterns = [
    path('get', GetArticleAPIView.as_view(), name='getArticle'),
    path('detail', ArticleDetailAPIView.as_view(), name='article_detail'),
    path('search', SearchArticleAPIView.as_view(), name='search_article'),
    path('publish', PublishArticleAPIView.as_view(), name='publish_article'),
    path('like', LikeArticleAPIView.as_view()),
    path('hot', HotArticleAPIView.as_view()),
    path('recommend', RecommendArticleAPIView.as_view())
]

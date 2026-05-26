import logging
from django.core.cache import cache
from django.db.models import F
from rest_framework.pagination import PageNumberPagination
from rest_framework import permissions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Article
from .serializers import ArticleSerializer
from .utils import (
    build_article_detail_cache_key,
    build_article_list_cache_key,
    build_article_search_cache_key,
)


logger = logging.getLogger(__name__)


def invalidate_article_caches(article_id=None):
    try:
        cache.delete_pattern("article_list_page_*")
        cache.delete_pattern("article_search_*")
    except AttributeError:
        logger.warning("Current cache backend does not support delete_pattern")
    cache.delete("hot_articles")
    cache.delete("recommend_articles")
    if article_id is not None:
        cache.delete(build_article_detail_cache_key(article_id))


class RecommendArticleAPIView(APIView):
    def get(self, request):
        cache_key = "recommend_articles"
        data = cache.get(cache_key)
        if data is not None:
            return Response({'code': 200, 'data': data})

        articles = Article.objects.order_by('-up', '-publish_time')[:5]
        serializer = ArticleSerializer(articles, many=True)
        data = serializer.data
        cache.set(cache_key, data, timeout=120)
        return Response({'code': 200, 'data': data})


class HotArticleAPIView(APIView):
    def get(self, request):
        cache_key = "hot_articles"
        data = cache.get(cache_key)
        if data is not None:
            return Response({'code': 200, 'data': data})

        articles = Article.objects.order_by('-up')[:10]
        serializer = ArticleSerializer(articles, many=True)
        data = serializer.data
        cache.set(cache_key, data, timeout=300)
        return Response({'code': 200, 'data': data})


class ArticleDetailAPIView(APIView):
    def get(self, request):
        article_id = request.query_params.get('id')
        if not article_id:
            return Response({'code': 400, 'message': '文章id不能为空'}, status=status.HTTP_400_BAD_REQUEST)

        cache_key = build_article_detail_cache_key(article_id)
        data = cache.get(cache_key)
        if data is not None:
            return Response({'code': 200, 'data': data})

        try:
            article = Article.objects.select_related("author").get(id=article_id)
        except Article.DoesNotExist:
            return Response({'code': 404, 'message': '文章不存在'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ArticleSerializer(article)
        data = serializer.data
        cache.set(cache_key, data, timeout=120)
        return Response({'code': 200, 'data': data})


class LikeArticleAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        article_id = request.data.get('id')
        action = request.data.get('action')

        if action not in ['up', 'down']:
            return Response({'code': 400, 'message': '参数错误'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            Article.objects.get(id=article_id)
        except Article.DoesNotExist:
            return Response({'code': 404, 'message': '文章不存在'}, status=status.HTTP_404_NOT_FOUND)

        if action == 'up':
            Article.objects.filter(id=article_id).update(up=F('up') + 1)
        else:
            Article.objects.filter(id=article_id).update(down=F('down') + 1)

        invalidate_article_caches(article_id=article_id)
        return Response({'code': 200, 'message': '操作成功'})


class GetArticleAPIView(APIView):
    def get(self, request):
        paginator = PageNumberPagination()
        paginator.page_size = 10
        page = request.GET.get('page', 1)
        cache_key = build_article_list_cache_key(page, paginator.page_size)
        payload = cache.get(cache_key)
        if payload is not None:
            return Response({'code': 200, **payload})

        articles = Article.objects.select_related("author").all()
        page_obj = paginator.paginate_queryset(articles, request)
        serializer = ArticleSerializer(page_obj, many=True)
        payload = {
            'data': serializer.data,
            'total_pages': paginator.page.paginator.num_pages,
        }
        cache.set(cache_key, payload, timeout=60)
        return Response({'code': 200, **payload})


class SearchArticleAPIView(APIView):
    def get(self, request):
        keyword = request.query_params.get('question', '').strip()

        if not keyword:
            return Response({'code': 400, 'message': '请输入搜索关键词'}, status=status.HTTP_400_BAD_REQUEST)

        cache_key = build_article_search_cache_key(keyword)

        data = cache.get(cache_key)
        if data is not None:
            return Response({'code': 200, "data": data})

        articles = Article.objects.select_related("author").filter(question__icontains=keyword)
        serializer = ArticleSerializer(articles, many=True)
        data = serializer.data

        cache.set(cache_key, data, timeout=60)
        return Response({'code': 200, "data": data})


class PublishArticleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            invalidate_article_caches()
            return Response({'code': 200, "message": '发布成功'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from django.shortcuts import render
from rest_framework.response import Response
from .serializers import ArticleSerializer
from rest_framework.views import APIView
from rest_framework import status, permissions
from .models import Article
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
import hashlib
from django.db.models import F
from rest_framework.pagination import PageNumberPagination

from django.core.cache import cache

# 推荐文章功能
class RecommendArticleAPIView(APIView):
    def get(self, request):
        cache_key = "recommend_articles"

        data = cache.get(cache_key)
        if data:
            print("推荐走缓存")
            return Response({'code': 200, 'data': data})

        articles = Article.objects.order_by('-up', '-publish_time')[:5]
        serializer = ArticleSerializer(articles, many=True)

        data = serializer.data

        cache.set(cache_key, data, timeout=120)

        print("推荐走数据库")
        return Response({'code': 200, 'data': data})

# 热门文章功能
class HotArticleAPIView(APIView):
    def get(self, request):
        cache_key = "hot_articles"

        data = cache.get(cache_key)
        if data:
            print("热门走缓存")
            return Response({'code': 200, 'data': data})

        articles = Article.objects.order_by('-up')[:10]
        serializer = ArticleSerializer(articles, many=True)

        data = serializer.data

        cache.set(cache_key, data, timeout=300)

        print("热门走数据库")
        return Response({'code': 200, 'data': data})

# 文章点赞功能
class LikeArticleAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        article_id = request.data.get('id')
        action = request.data.get('action')

        if action not in ['up', 'down']:
            return Response({'code': 400, 'message': '参数错误'})

        try:
            Article.objects.get(id=article_id)
        except Article.DoesNotExist:
            return Response({'code': 404, 'message': '文章不存在'})

        # 原子性更新
        if action == 'up':
            Article.objects.filter(id=article_id).update(up=F('up') + 1)
        else:
            Article.objects.filter(id=article_id).update(down=F('down') + 1)

        # 清缓存（简单方案：清空所有文章相关缓存）
        cache.delete_pattern("article_list_page_*")  # 如果cache backend支持
        cache.delete("hot_articles")
        cache.delete("recommend_articles")

        return Response({'code': 200, 'message': '操作成功'})


# 获取文章视图类
class GetArticleAPIView(APIView):
    def get(self, request):
        paginator = PageNumberPagination()
        paginator.page_size = 10  # 每页10条

        articles = Article.objects.all().order_by('-publish_time')
        page_obj = paginator.paginate_queryset(articles, request)

        # 缓存分页后的结果
        page = request.GET.get('page', 1)
        cache_key = f"article_list_page_{page}"
        data = cache.get(cache_key)

        if not data:
            serializer = ArticleSerializer(page_obj, many=True)
            data = serializer.data
            cache.set(cache_key, data, timeout=60)

        return Response({
            'code': 200,
            'data': data,
            'total_pages': page_obj.paginator.num_pages  # 改成 page_obj
        })


class SearchArticleAPIView(APIView):
    def get(self, request):
        keyword = request.query_params.get('question', '').strip()

        if not keyword:
            return Response({'code': 400, 'message': '请输入搜索关键词'})

        # 安全的缓存键
        keyword_hash = hashlib.md5(keyword.encode()).hexdigest()
        cache_key = f"article_search_{keyword_hash}"

        data = cache.get(cache_key)
        if data:
            print("搜索走缓存")
            return Response({'code': 200, "data": data})

        articles = Article.objects.filter(question__icontains=keyword)
        serializer = ArticleSerializer(articles, many=True)
        data = serializer.data

        cache.set(cache_key, data, timeout=60)
        print("搜索走数据库")
        return Response({'code': 200, "data": data})


# 发布文章视图类
# @method_decorator(csrf_exempt, name='dispatch')
class PublishArticleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid():
            # 关键修改：手动将当前认证用户设置为作者
            # 假设 Article 模型中的 author 字段关联到 User 模型
            serializer.save(author=request.user)
            cache.delete_pattern("article_list_page_*")
            cache.delete("recommend_articles")
            cache.delete("hot_articles")
            # 额外优化：设置初始分数
            # 也可以在这里设置 up=0, down=0，而不是依赖前端
            # serializer.save(author=request.user, up=0, down=0)

            return Response({'code': 200, "message": '发布成功'})
        else:
            # 你现在可以查看打印出的错误信息，但应该不需要了
            print("ArticleSerializer Errors:", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from django.shortcuts import render
from rest_framework.response import Response
from .serializers import ArticleSerializer
from rest_framework.views import APIView
from rest_framework import status, permissions
from .models import Article
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator



# 获取文章视图类
class GetArticleAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # 处理GET请求
        articles = Article.objects.all()
        serializer = ArticleSerializer(articles, many=True)
        return Response({'code': 200, "data": serializer.data})

class SearchArticleAPIView(APIView):
    def post(self, request, *args, **kwargs):
        # 处理POST请求
        articles = Article.objects.filter(question__icontains=request.data.get('question'))
        serializer = ArticleSerializer(articles, many=True)
        return Response({'code': 200, "data": serializer.data})

# 发布文章视图类
@method_decorator(csrf_exempt, name='dispatch')
class PublishArticleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid():
            # 🌟 关键修改：手动将当前认证用户设置为作者
            # 假设 Article 模型中的 author 字段关联到 User 模型
            serializer.save(author=request.user)

            # 🌟 额外优化：设置初始分数
            # 也可以在这里设置 up=0, down=0，而不是依赖前端
            # serializer.save(author=request.user, up=0, down=0)

            return Response({'code': 200, "message": '发布成功'})
        else:
            # 你现在可以查看打印出的错误信息，但应该不需要了
            print("ArticleSerializer Errors:", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
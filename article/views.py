from django.shortcuts import render

# Create your views here.
from rest_framework.response import Response
from .serializers import ArticleSerializer
from rest_framework.views import APIView
from rest_framework import status, permissions
from .models import Article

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
class PublishArticleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, *args, **kwargs):
        # 处理POST请求
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, "message": '发布成功'})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
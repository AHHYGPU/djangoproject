from django.shortcuts import render

# Create your views here.
from rest_framework.response import Response
from .serializers import NavigationSerializer
from rest_framework.views import APIView
from rest_framework import status
from .models import Navigation


# 获取导航栏视图类
class GetNavigationAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # 处理GET请求
        navigation = Navigation.objects.all()  # 拿到所有导航
        serializer = NavigationSerializer(navigation, many=True)  # 将QuerySet数据类型转成JSON数据类型
        return Response({'code': 200, "data": serializer.data})
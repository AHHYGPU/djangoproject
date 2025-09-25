from rest_framework import status # status 模块包含了一组 HTTP 状态码
from rest_framework.response import Response # Response 类用于构造 API 的响应
from rest_framework.views import APIView # APIView 是所有视图类的基类，提供了对请求和响应的封装，以及对 HTTP 方法的初步处理
from .serializers import UserSerializer


class RegisterAPIView(APIView):
    def post(self, request): # 将处理 HTTP POST 请求
        serializer = UserSerializer(data=request.data) # 客户端发送的JSON数据传递给序列化器，验证和创建用户对象
        if serializer.is_valid(): # 检查数据是否有效
            serializer.save() # 保存到数据库
            return Response({'code':200,'message':'注册成功'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
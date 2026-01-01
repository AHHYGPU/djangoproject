# from rest_framework import serializers
# from .models import Article
#
#
# class ArticleSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Article
#         fields = '__all__'
#
#     # TUDO 校验文章的长度，参考user\view中的校验方式，可以校验文章的长度，答案的长度啥的，点赞限制什么类型
#         # fields = ['username', 'password']
#         # extra_kwargs = {'password': {'write_only': True, 'min_length': 5}}
#
#     # def create(self, validated_data):
#     #     user = User.objects.create_user(
#     #         username=validated_data['username'],
#     #         password=validated_data['password'],
#     #     )
#     #     return user
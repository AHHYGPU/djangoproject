from rest_framework import serializers
from .models import Article


class ArticleSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Article
        fields = ["id", "question", "answer", "author", "up", "down", "publish_time"]
        read_only_fields = ["id", "author", "up", "down", "publish_time"]

    def validate_question(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("问题至少需要 5 个字符。")
        return value

    def validate_answer(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("答案至少需要 5 个字符。")
        return value

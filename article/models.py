from django.db import models

# Create your models here.
from django.db import models


class Article(models.Model):
    question = models.TextField()
    answer = models.TextField()
    author = models.CharField(max_length=120) # 唯一性，用作区别
    up = models.IntegerField(default=0)
    down = models.IntegerField(default=0)
    publish_time = models.DateTimeField(auto_now_add=True)
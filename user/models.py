from django.db import models


class User(models.Model):
    username = models.CharField(max_length=120)
    password = models.FloatField(default=0)

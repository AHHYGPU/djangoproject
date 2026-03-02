#!/bin/sh

echo "等待数据库连接..."

while ! nc -z $MYSQL_HOST $MYSQL_PORT; do
  sleep 1
done

echo "数据库已连接"

echo "执行数据库迁移..."
python manage.py migrate

echo "启动服务..."
exec "$@"
FROM python:3.12-slim

# 设置环境变量和创建工作目录合并
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Asia/Shanghai \
    APP_HOME=/app

WORKDIR $APP_HOME

# 安装系统依赖（合并所有apt操作）
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /app/media /app/static

# 先复制依赖文件（利用Docker缓存）
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制启动脚本并设置权限（合并COPY和chmod）
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

# 最后复制项目代码（最常变化的放最后）
COPY . .

# 收集静态文件
RUN python manage.py collectstatic --noinput

EXPOSE 8000

ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "djangoproject.wsgi:application"]
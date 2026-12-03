# Lab 05 A · 把 Lab 03 的工具服务打成镜像
# 构建：docker build -t lab-tools -f Dockerfile ..   （上下文是 public/data 目录，包含 csv 和 lab03/）
# 或直接用同目录的 docker-compose.yml：docker compose up -d --build

FROM python:3.11-slim

WORKDIR /app
RUN pip install --no-cache-dir fastapi "uvicorn[standard]"

# 数据和工具代码一起进镜像；线上应改为挂载只读卷或连数据库，这里为了 Lab 简单
COPY lab03 /app/data/lab03
COPY *.csv /app/data/

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

# 容器起来后每 30 秒查一次 /docs，连续 3 次失败算不健康
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/docs', timeout=3).status==200 else 1)"

CMD ["uvicorn", "lab03.tools_server:app", "--app-dir", "/app/data", "--host", "0.0.0.0", "--port", "8000"]

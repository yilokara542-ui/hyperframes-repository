FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg espeak-ng && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m vse && mkdir -p /data/media && chown -R vse /data
USER vse
ENV PYTHONUNBUFFERED=1
EXPOSE 8000

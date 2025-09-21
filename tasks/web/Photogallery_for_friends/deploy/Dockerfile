FROM python:3.11-slim

# Установка зависимостей
RUN apt-get update && apt-get install -y \
    wget unzip gnupg2 curl ca-certificates \
    fonts-liberation libnss3 libx11-xcb1 libxcomposite1 libxrandr2 \
    libxdamage1 libxfixes3 libxi6 libatk1.0-0 libatk-bridge2.0-0 \
    libcups2 libdrm2 libgbm1 libgtk-3-0 libxshmfence1 libpangocairo-1.0-0 \
    libpango-1.0-0 libxrender1 libxext6 libx11-6 xvfb \
    chromium chromium-driver

WORKDIR /app
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

RUN mkdir -p /app/uploads \
    && echo '<FilesMatch "\\.php$">\n    Deny from all\n</FilesMatch>' > /app/uploads/.htaccess

COPY . .

CMD ["python", "app.py"]

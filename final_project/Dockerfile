# Используем официальный облегченный образ Python 3.11
FROM python:3.11-slim

# Устанавливаем системные зависимости (libgomp1 необходим для работы LightGBM)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Задаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл зависимостей и устанавливаем библиотеки Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код веб-приложения и папку с обученными моделями
COPY app.py .
COPY artifacts/ ./artifacts/

# Открываем стандартный порт Streamlit
EXPOSE 8501

# Команда запуска веб-сервера Streamlit при старте контейнера
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

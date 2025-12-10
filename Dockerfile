# Используем официальный образ Python
FROM python:3.11-slim

# Устанавливаем зависимости
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё приложение
COPY . .

# Экспонируем порт
EXPOSE 8000

# Запускаем сервер
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
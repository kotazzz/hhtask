FROM python:3.13-slim

WORKDIR /app

# Копируем только метаданные сначала, чтобы закешировать слой установки зависимостей
COPY pyproject.toml ./ 

# Устанавливаем зависимости через pip
RUN pip install --no-cache-dir .

# Копируем код приложения
COPY main.py ./ 
COPY app/ ./app/

# Создаем пользователя
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["python", "main.py"]

# currency-alert

Python скрипт мониторинга курсов валют с уведомлениями в Telegram.

## Описание

Отслеживает курс USD и EUR с API ЦБ РФ. При изменении курса больше заданного порога отправляет уведомление в Telegram.

## Стек

- Python 3.11
- requests
- pytest (5 тестов)
- flake8
- Docker
- GitLab CI/CD

## CI/CD

Проект настроен на self-hosted GitLab с автоматическим пайплайном:
- **test** — запуск pytest
- **lint** — проверка кода flake8

## Запуск

```bash
cp .env.example .env
# заполни .env своими данными
docker build -t currency-alert .
docker run --env-file .env currency-alert
```

## Скриншот пайплайна

![GitLab CI Pipeline](docs/pipeline.png)

## Переменные окружения

| Переменная | Описание |
|------------|----------|
| THRESHOLD | Порог изменения курса в % (по умолчанию 1.0) |
| TELEGRAM_TOKEN | Токен Telegram бота |
| TELEGRAM_CHAT_ID | ID чата для уведомлений |

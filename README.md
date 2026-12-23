## Структура проекта

```text
rag/
├── diagrams/          # Архитектурные диаграммы
├── faiss_index/       # Векторный индекс
├── knowledge_base/    # Подготовленная база знаний
├── logs/              # Логи и результаты тестирования
├── scripts/           # Подготовка и обновление данных
├── source_data/       # Исходные документы
├── bot.py             # Telegram-бот
├── embeddings.py      # Генерация эмбеддингов
├── llm.py             # Интеграция с YandexGPT
├── pipeline.py        # RAG-пайплайн
├── prompts.py         # Системный промпт
├── security.py        # Фильтрация вредоносных чанков
├── query_logger.py    # Логирование запросов
├── golden_questions.txt
├── golden_questions_before.txt
├── index_manifest.json
└── terms_map.json
```

## Настройка окружения

```bash
cp .env.example .env
```

Заполнить переменные окружения:

```env
YANDEX_FOLDER_ID=
YANDEX_API_KEY=
TELEGRAM_BOT_TOKEN=
```

## Запуск через Docker

```bash
docker compose up -d --build
```

Просмотр логов:

```bash
docker compose logs -f bot
```

Остановка:

```bash
docker compose down
```

## Локальный запуск

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m rag.bot
```

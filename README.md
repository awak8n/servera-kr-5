# КР №5

## Структура проекта

```
├── app/
│   ├── main.py          # Точка входа, WebSocket маршруты
│   ├── schemas.py       # Pydantic модели
│   ├── storage.py       # In-memory хранилище задач
│   ├── dependencies.py  # Зависимости (auth, admin, storage)
│   ├── room_manager.py  # Менеджер WebSocket-комнат
│   └── routers/
│       ├── tasks.py     # /tasks
│       ├── users.py     # /users
│       └── admin.py     # /admin
├── tests/
│   ├── conftest.py
│   ├── test_tasks.py
│   ├── test_websocket.py
│   └── test_dependencies_and_routing.py
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── requirements.txt
```

---

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

Документация API: http://localhost:8000/docs

---

## Запуск в Docker

```bash
docker compose up --build
```

Проверка:
```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
# []

curl http://localhost:8000/health
# {"status":"ok","env":"docker"}
```

---

## Запуск тестов

```bash
pytest
pytest -v           # подробный вывод
pytest tests/test_tasks.py -v
pytest tests/test_websocket.py -v
pytest tests/test_dependencies_and_routing.py -v
```

---

## Ключевые сценарии API

### Авторизация
Все запросы к `/tasks`, `/users`, `/admin` требуют заголовок `X-User-Id`.  
Для admin-маршрутов также нужен `X-User-Role: admin`.

```bash
# Создать задачу
curl -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{"title":"Моя задача","priority":3}'

# Список своих задач
curl http://localhost:8000/tasks -H "X-User-Id: 10"

# Фильтрация
curl "http://localhost:8000/tasks?status=todo&min_priority=2" -H "X-User-Id: 10"

# Изменить статус
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{"status":"done"}'

# Удалить
curl -X DELETE http://localhost:8000/tasks/1 -H "X-User-Id: 10"

# Статистика (только admin)
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" -H "X-User-Role: admin"
```

### WebSocket
```bash
# Подключиться к комнате (например, через wscat)
wscat -c "ws://localhost:8000/ws/rooms/general?username=alice"

# Отправить сообщение
{"type": "message", "text": "Всем привет!"}

# Список пользователей комнаты
curl http://localhost:8000/rooms/general/users
```

---

## HTTP-статусы

| Код | Когда |
|-----|-------|
| 200 | Успешный GET/PATCH |
| 201 | Успешный POST |
| 204 | Успешный DELETE |
| 401 | Нет/неверный X-User-Id |
| 403 | Нет прав (не admin) |
| 404 | Ресурс не найден или чужой |
| 422 | Ошибка валидации |

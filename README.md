# BuyItNow · Latvia

React / Vite, FastAPI, SQL через psycopg и sqlite3. Английский интерфейс, цены объявлений в EUR.
Проверено на Python 3.12 и Node 24. Команды запускаются из корня проекта в двух терминалах.

## 1. API

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m uvicorn app.main:app --reload --port 8015
```

Swagger доступен на порту 8015 по пути /docs. Тесты из backend с активной .venv — `python -m unittest -v`.
Корневой main.py — отдельный старый клиент модели, ему нужен ML_ACCESS_CODE в окружении.

## 2. Сайт

```bash
cd frontend
npm ci
npm run dev -- --host 0.0.0.0 --port 5173
```

Откройте порт 5173. Vite проксирует /api, /demo и /uploads на порт 8015.
Проверка сборки — `npm run build`. Для размещения dist нужен такой же прокси и возврат index.html для маршрутов React.

## Демо

Без настроек Supabase локальная база backend/market-empty.db создаётся пустой. Только при явном SEED_DEMO=1 локально используется отдельная backend/market.db. В ней при пустой таблице пользователей создаются 10 примеров, демонстрационные курсы и аккаунт demo@example.com / Marketplace123.
Фото, характеристики и оценки примеров иллюстративные. Источники изображений указаны в backend/demo/sources.txt. Перед публичным размещением проверьте права на изображения или замените своими.
Демо-аккаунт общий, не используйте для личных данных.

## Supabase

Скопируйте backend/.env.example в backend/.env и задайте DATABASE_URL (postgresql:// с SSL, прямое подключение или session pooler), SUPABASE_URL и SUPABASE_SECRET_KEY (новый серверный ключ). При частичной настройке Supabase переход на SQLite заблокирован. В PostgreSQL автозаполнение выключено всегда. Перезапустите API.
Ожидается ранее согласованная схема PostgreSQL после миграции V1 со всеми восемью таблицами и публичный бакет car-images с поддержкой WebP. API не изменяет структуру Supabase и не добавляет туда тестовые записи. Проверьте RLS и закройте прямую запись через Data API для anon и authenticated.
Авторизация работает через public.users и user_sessions, пароли Argon2. После очистки базы создайте пользователя через Sign up. Для смены валют добавьте запись currency_rate с количеством единиц каждой валюты за 1 EUR. Используется последняя запись по updated_at.
Бакет доступен для публичного чтения. Удаление строк напрямую из SQL не очищает Storage.

## Оценка

Задайте PREDICT_URL, ML_ACCESS_CODE и ML_PRICE_FIELD. По умолчанию ожидается JSON с числом predicted_price в EUR. Запрос строится в backend/app/services/prediction_service.py. Перед выставлением реальных цен проверьте валюту и формат ответа сервера. Новые объявления можно публиковать без модели. При доступной оценке интервал ±10% отмечается как Fair price. Оценка информационная.

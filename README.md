# MosPolyFormula Backend

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"

# Создать базу данных (если ещё не создана)
.venv\Scripts\python -c "import psycopg; c=psycopg.connect('postgresql://postgres:postgres@localhost:5432/postgres', autocommit=True); c.execute('CREATE DATABASE mospolyformula'); c.close()"

# Применить миграции
alembic upgrade head

# Запустить сервер
uvicorn app.main:app --reload
```

Страница доступна на: `http://localhost:8000/`



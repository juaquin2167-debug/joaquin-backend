# Backend LSC

API REST en FastAPI para autenticacion, busqueda de palabras, validacion de frases, videos y diagnosticos.

## Requisitos

- Python 3.10+
- PostgreSQL

## Variables de entorno

El archivo `.env` en esta carpeta debe contener:

```env
DATABASE_URL=postgresql+psycopg2://postgres:root@localhost:5432/db_juaquin
JWT_SECRET=change_me_please
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
RATE_LIMIT_DEFAULT=100/minute
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_SERVICE_ROLE_KEY=tu_service_role_key
SUPABASE_BUCKET_NAME=juaquin
```

## Instalacion

Desde la raiz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

## Migraciones

Alembic esta configurado en `backend/alembic.ini` y lee `DATABASE_URL` desde `backend/.env`.

```powershell
cd backend
alembic revision --autogenerate -m "mensaje"
alembic upgrade head
```

## Carga de datos

El script `scripts/seed_data.py` carga `../data/vocabulario_lsc.xlsx`, `../data/sinonimos.csv` y los videos de `../videos` usando la base configurada en `backend/.env`.

Desde `backend/`:

```powershell
python scripts/seed_data.py
```

Probar sin guardar cambios:

```powershell
python scripts/seed_data.py --dry-run
```

Cargar solo palabras y sinonimos sin videos:

```powershell
python scripts/seed_data.py --skip-videos
```

## Videos en Supabase Storage

Los enlaces publicos del bucket se guardan en `videos.file_path`. El endpoint
`GET /video/{word_id}` mantiene compatibilidad: si `videos.video_data` tiene bytes
los sirve desde la base; si `videos.file_path` es una URL `http/https`, redirige al
archivo en Supabase.

Crear el bucket `juaquin`, subir los videos locales de `../videos` y guardar las
URLs en la base:

```powershell
cd backend
python scripts/setup_supabase_storage.py
```

Probar sin subir ni guardar cambios:

```powershell
python scripts/setup_supabase_storage.py --dry-run
```

Si el bucket ya existe:

```powershell
python scripts/setup_supabase_storage.py --skip-create-bucket
```

Crear un usuario usando la misma encriptacion `pbkdf2_sha256` del login:

```powershell
python scripts/create_user.py --username admin --email admin@example.com
```

Tambien puedes pasar el password por argumento para automatizar:

```powershell
python scripts/create_user.py --username admin --password "cambia_esto"
```

## Ejecutar

Desde la raiz del proyecto:

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Swagger queda disponible en:

```text
http://127.0.0.1:8000/docs
```

## Rate limit

El backend usa SlowAPI. El limite global se configura con `RATE_LIMIT_DEFAULT` en `.env`.

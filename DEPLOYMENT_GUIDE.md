# HQ District System Deployment Guide

## 1. Prerequisites
- Docker and Docker Compose installed
- Copy `.env.example` to `.env` and fill with correct values
- Ensure ports 80 and 8000 are available

## 2. Build and Run (Production)
```bash
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d
```

## 3. Initialize Database and Static Files
```bash
docker compose -f docker-compose.prod.yml run --rm backend python manage.py migrate
docker compose -f docker-compose.prod.yml run --rm backend python manage.py collectstatic --noinput
```

## 4. Verify Services
- Frontend → http://localhost/
- Backend API → http://localhost:8000/api/

## 5. Optional: Stop or Restart
```bash
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml restart
```

## 6. Security Notes
- Always set a strong `SECRET_KEY` and `POSTGRES_PASSWORD`
- Never commit `.env` files
- Use HTTPS (TLS) in production
- Rotate credentials periodically

## 7. For Local Development
- You can still use `docker-compose.yml` with `DEBUG=True` for testing.

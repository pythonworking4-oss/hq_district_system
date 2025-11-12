Production Deployment Checklist
===============================

1. Ensure environment variables are set (do not commit `.env`):
   - SECRET_KEY (required)
   - POSTGRES_PASSWORD (required)
   - POSTGRES_USER, POSTGRES_DB (optional)
   - DATABASE_URL (optional override)
   - ALLOWED_HOSTS (comma-separated list)
   - DEBUG (set to False)

2. Use `docker-compose.prod.yml` which expects secrets from env variables or a secret manager.

3. Run migrations and collectstatic during deployment:
   ```bash
   docker compose -f docker-compose.prod.yml run --rm backend python manage.py migrate
   docker compose -f docker-compose.prod.yml run --rm backend python manage.py collectstatic --noinput
   ```

4. Use HTTPS (TLS) at the frontend (nginx) and set `SECURE_SSL_REDIRECT=True`.

5. Rotate any credentials that were previously committed and update CI secrets.

6. Use GitHub Actions / CI secrets rather than embedding passwords in workflow files.

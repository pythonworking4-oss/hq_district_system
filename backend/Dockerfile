FROM python:3.11-slim

# set workdir
WORKDIR /app

# system deps for psycopg2, etc.
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

# copy requirements and install
COPY requirements.txt /app/requirements.txt
RUN python -m pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt

# copy project
COPY . /app

# create non-root user
RUN addgroup --system app && adduser --system --ingroup app app
RUN chown -R app:app /app
USER app

# production command (gunicorn)
CMD ["gunicorn", "project.wsgi:application", "-w", "4", "-b", "0.0.0.0:8000", "--log-level", "info"]

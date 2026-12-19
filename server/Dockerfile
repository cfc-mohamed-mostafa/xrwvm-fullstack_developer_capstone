# Build the React application first.
FROM node:18-alpine AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Run Django and serve the React build from the same process/origin.
FROM python:3.12-slim AS django-runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_DEBUG=False

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY manage.py ./manage.py
COPY djangoproj ./djangoproj
COPY djangoapp ./djangoapp
COPY frontend ./frontend
COPY --from=frontend-build /app/frontend/build ./frontend/build

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "djangoproj.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]

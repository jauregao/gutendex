FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# bzip2 is needed by updatecatalog to extract the Gutenberg RDF archive;
# libpq is needed by psycopg2-binary at runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends bzip2 libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0

COPY . .

RUN mkdir -p /app/staticfiles /app/media /app/catalog_files

EXPOSE 8000

# If LOAD_CATALOG_IF_EMPTY=true and the books table is empty, the catalog is
# loaded in the background on startup. Once books exist, later restarts skip it.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && if [ \"$LOAD_CATALOG_IF_EMPTY\" = \"true\" ] && ! python manage.py shell -c 'from books.models import Book; import sys; sys.exit(0 if Book.objects.exists() else 1)'; then python manage.py updatecatalog & fi; exec gunicorn gutendex.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 3"]

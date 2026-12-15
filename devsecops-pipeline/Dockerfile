FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NOTES_DB=/data/notes.db

WORKDIR /srv
COPY requirements.txt .
# Patch OS packages, install the app's dependencies, then remove pip and its
# vendored libraries: the running service never needs them, and they would
# otherwise ship known CVEs in the image.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip setuptools wheel \
    && rm -rf /usr/local/lib/python3.13/ensurepip

COPY app ./app
COPY wsgi.py .

RUN useradd --system --uid 10001 notes \
    && mkdir /data && chown notes /data
USER 10001

EXPOSE 8000
HEALTHCHECK CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "wsgi:app"]

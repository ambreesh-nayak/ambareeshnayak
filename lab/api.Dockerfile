FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY lab/requirements.txt /app/requirements.txt
RUN python -m pip install --no-cache-dir "pip==26.2" \
    && python -m pip install --no-cache-dir -r requirements.txt
COPY phone_lab.py phonenumbers_example.py /app/
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--workers=2", "--worker-tmp-dir=/tmp", "phone_lab:app"]

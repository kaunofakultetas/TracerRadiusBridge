FROM python:3.13.12-slim

WORKDIR /app

# Setup Tracer Radius Bridge
RUN pip install --no-cache-dir    \
    requests==2.32.5               \
    pytz==2025.2


COPY . .


CMD ["python", "-u", "main.py"]
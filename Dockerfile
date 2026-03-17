FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY sonarqube_reporter.py .
COPY templates/ ./templates/
COPY config/ ./config/

RUN mkdir -p /app/reports


ENV PYTHONUNBUFFERED=1
ENV SONAR_URL=""
ENV SONAR_TOKEN=""

# Default cmd
CMD ["python", "sonarqube_reporter.py", "--help"]

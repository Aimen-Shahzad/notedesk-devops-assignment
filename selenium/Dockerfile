FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /suite

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY test_notedesk.py .

ENTRYPOINT ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/reports/report.xml"]

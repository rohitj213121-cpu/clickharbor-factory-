FROM python:3.11-slim
RUN apt-get update && apt-get install -y git patch && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git clone https://github.com /app && git checkout cdab890e57a30a9f437b88ce9652f7bfce980c1f && pip install --no-cache-dir -e . pytest

FROM python:3.11-slim

# Install LilyPond and required dependencies
RUN apt-get update && apt-get install -y \
    lilypond \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

EXPOSE 5000

CMD ["python", "ide_server.py"]

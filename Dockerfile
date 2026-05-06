FROM python:3.13-slim

WORKDIR /app

# Install system dependencies: ffmpeg, aria2, wget, git, build-essential
RUN apt-get update && apt-get install -y \
    ffmpeg \
    aria2 \
    wget \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all bot files
COPY . .

# Make sure start.sh is executable
RUN chmod +x start.sh

# Expose port for Flask
EXPOSE 8080

# Run the start script
CMD ["./start.sh"]

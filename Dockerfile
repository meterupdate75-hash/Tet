# Use Python with Java (OpenJDK 17)
FROM python:3.10-slim

# Install Java and other tools
RUN apt-get update && apt-get install -y \
    openjdk-17-jdk \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first (for caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download apktool.jar and signer.jar
RUN wget -O apktool.jar "https://raw.githubusercontent.com/iBotPeaches/Apktool/master/scripts/apktool.jar" \
    && wget -O signer.jar "https://github.com/fornwall/apksigner/releases/download/1.0/apksigner.jar"

# Copy bot files
COPY bot.py obfuscator.py ./

# Create directories
RUN mkdir -p uploads outputs

# Environment variable (set on Railway)
ENV BOT_TOKEN=""

# Command to run
CMD ["python", "bot.py"]
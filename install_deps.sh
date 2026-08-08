#!/bin/bash
echo "[*] Installing dependencies..."
pkg update -y && pkg upgrade -y
pkg install python openjdk-17 wget curl unzip -y
pip install telebot
echo "[*] Downloading apktool.jar (if not present)..."
if [ ! -f apktool.jar ]; then
    wget -O apktool.jar "https://raw.githubusercontent.com/iBotPeaches/Apktool/master/scripts/apktool.jar"
fi
echo "[*] Downloading signer.jar (if not present)..."
if [ ! -f signer.jar ]; then
    wget -O signer.jar "https://github.com/fornwall/apksigner/releases/download/1.0/apksigner.jar"
fi
echo "[*] Creating directories..."
mkdir -p uploads outputs
chmod +x start.sh
echo "[+] Setup complete. Edit bot.py with your token and run ./start.sh"
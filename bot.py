#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import subprocess
import shutil
import zipfile
import random
import string
import logging
import telebot
from telebot import types

# ---------- CONFIG ----------
BOT_TOKEN = "8813753082:AAHMMM-VpRBK-SUqaMfC3dFAsXUFoO5X4Ps"   # @BotFather se le
ADMIN_ID = 8275704082               # apna Telegram user ID (optional)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

APKTOOL = os.path.join(BASE_DIR, "apktool.jar")
SIGNER = os.path.join(BASE_DIR, "signer.jar")
OBFUSCATOR = os.path.join(BASE_DIR, "obfuscator.py")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# ---------- UTILITY ----------
def run_cmd(cmd, cwd=None, timeout=300):
    proc = subprocess.Popen(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = proc.communicate(timeout=timeout)
    return out.decode('utf-8', errors='ignore'), err.decode('utf-8', errors='ignore'), proc.returncode

def edit_progress(msg, text):
    try:
        bot.edit_message_text(text, chat_id=msg.chat.id, message_id=msg.message_id)
    except:
        pass

# ---------- CORE PROCESSING ----------
def process_apk(input_apk, msg):
    base = os.path.splitext(os.path.basename(input_apk))[0]
    work = os.path.join(UPLOAD_DIR, base + "_work")
    os.makedirs(work, exist_ok=True)

    # Step 1: Decompile
    edit_progress(msg, "⚙️ Decompiling with apktool...")
    dec_dir = os.path.join(work, "dec")
    cmd = f"java -jar {APKTOOL} d {input_apk} -o {dec_dir} -f"
    out, err, ret = run_cmd(cmd, cwd=work)
    if ret != 0:
        raise Exception(f"Decompile failed: {err[:200]}")

    # Step 2: Obfuscate (if obfuscator.py exists)
    if os.path.exists(OBFUSCATOR):
        edit_progress(msg, "🛠️ Obfuscating smali... (may take time)")
        cmd = f"python {OBFUSCATOR} {dec_dir}"
        out, err, ret = run_cmd(cmd, cwd=work)
        if ret != 0:
            raise Exception(f"Obfuscation error: {err[:200]}")
    else:
        edit_progress(msg, "⚠️ No obfuscator found, skipping...")

    # Step 3: Rebuild
    edit_progress(msg, "🔨 Rebuilding APK...")
    rebuilt = os.path.join(work, "rebuilt.apk")
    cmd = f"java -jar {APKTOOL} b {dec_dir} -o {rebuilt} -f"
    out, err, ret = run_cmd(cmd, cwd=work)
    if ret != 0:
        raise Exception(f"Rebuild failed: {err[:200]}")

    # Step 4: Sign
    edit_progress(msg, "✍️ Signing APK (for Play Protect bypass)...")
    signed = os.path.join(OUTPUT_DIR, f"{base}_FUD_signed.apk")
    if os.path.exists(SIGNER):
        cmd = f"java -jar {SIGNER} --in {rebuilt} --out {signed}"
        out, err, ret = run_cmd(cmd, cwd=work)
        if ret != 0:
            # fallback: try to sign with jarsigner using debug key
            try:
                keystore = os.path.join(BASE_DIR, "debug.keystore")
                if not os.path.exists(keystore):
                    # create debug keystore if missing
                    subprocess.run(f'keytool -genkey -v -keystore {keystore} -alias android -keyalg RSA -keysize 2048 -validity 10000 -storepass android -keypass android -dname "CN=Android Debug, OU=, O=, L=, ST=, C=US"', shell=True, check=True)
                subprocess.run(f'jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore {keystore} -storepass android -keypass android {rebuilt} android', shell=True, check=True)
                shutil.copy(rebuilt, signed)
            except:
                shutil.copy(rebuilt, signed)
                logger.warning("Signing failed, returned unsigned")
    else:
        shutil.copy(rebuilt, signed)
        logger.warning("No signer, returned unsigned")

    # Cleanup work dir (optional)
    # shutil.rmtree(work, ignore_errors=True)

    return signed

# ---------- BOT HANDLERS ----------
@bot.message_handler(commands=['start'])
def start_cmd(msg):
    txt = (
        "<b>🔥 APK FUD Bot – Sir Demvil Edition</b>\n\n"
        "Send me any APK file and I will:\n"
        "• Decompile with apktool\n"
        "• Obfuscate smali (string encryption, junk code, etc.)\n"
        "• Rebuild and sign\n"
        "• Return a <b>FUD (Fully Undetectable)</b> APK\n\n"
        "📤 Just upload your APK and wait for the magic."
    )
    bot.reply_to(msg, txt, parse_mode="HTML")

@bot.message_handler(content_types=['document'])
def handle_doc(msg):
    doc = msg.document
    if not doc.file_name.endswith('.apk'):
        bot.reply_to(msg, "❌ Please send an .apk file.")
        return

    processing = bot.reply_to(msg, "⏳ Downloading APK...")
    try:
        file_info = bot.get_file(doc.file_id)
        down = bot.download_file(file_info.file_path)
        input_apk = os.path.join(UPLOAD_DIR, doc.file_name)
        with open(input_apk, 'wb') as f:
            f.write(down)

        output_apk = process_apk(input_apk, processing)

        with open(output_apk, 'rb') as f:
            bot.send_document(msg.chat.id, f, caption="✅ <b>FUD APK ready!</b> Bypass Play Protect & enjoy.", parse_mode="HTML", reply_to_message_id=msg.message_id)

        bot.edit_message_text("✅ Done! Check the file above.", chat_id=msg.chat.id, message_id=processing.message_id)

        # Clean input
        os.remove(input_apk)

    except Exception as e:
        bot.edit_message_text(f"❌ Error: {str(e)}", chat_id=msg.chat.id, message_id=processing.message_id)
        logger.error(e)

# ---------- RUN ----------
if __name__ == "__main__":
    print("🔥 Sir Demvil APK FUD Bot started...")
    bot.polling(none_stop=True, interval=0, timeout=30)
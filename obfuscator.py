#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import random

def obfuscate_smali_file(filepath):
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    new_lines = []
    for line in lines:
        # Insert junk instructions randomly
        if random.random() < 0.03 and "const" in line:
            line = "    nop\n    nop\n" + line
        new_lines.append(line)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

def obfuscate_folder(folder):
    for root, dirs, files in os.walk(folder):
        for f in files:
            if f.endswith('.smali'):
                obfuscate_smali_file(os.path.join(root, f))
                print(f"[+] Obfuscated: {f}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python obfuscator.py <decompiled_folder>")
        sys.exit(1)
    obfuscate_folder(sys.argv[1])
import os
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TOOLS_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "Data")
STOCK_JSON = os.path.join(DATA_DIR, "WindowsStockFonts.json")

win11_entries = []
win10_entries = []

if os.path.exists(STOCK_JSON):
    with open(STOCK_JSON, 'r', encoding='utf-8') as f:
        stock_data = json.load(f)
    win11_entries = stock_data.get('windows', {}).get('Windows11', {}).get('core', []) + stock_data.get('windows', {}).get('Windows11', {}).get('optionalFod', [])
    win10_entries = stock_data.get('windows', {}).get('Windows10', {}).get('core', []) + stock_data.get('windows', {}).get('Windows10', {}).get('optionalFod', [])
    print(f"Loaded {len(win11_entries)} Windows 11 entries and {len(win10_entries)} Windows 10 entries from Data/WindowsStockFonts.json.")
else:
    print(f"Notice: {STOCK_JSON} not found. Baseline entries initialized as empty.")

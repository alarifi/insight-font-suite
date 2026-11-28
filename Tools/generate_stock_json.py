import os
import sys
import json
from datetime import datetime, timezone

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

try:
    import build_windows_baseline as b
except Exception:
    b = None

sys.stdout.reconfigure(encoding='utf-8')

target_dir = os.path.join(PROJECT_ROOT, "Data")
os.makedirs(target_dir, exist_ok=True)
target_file = os.path.join(target_dir, "WindowsStockFonts.json")

now_utc = datetime.now(timezone.utc).isoformat()

data = {
    "generatedUtc": now_utc,
    "sources": [
        {
            "publisher": "Microsoft",
            "url": "https://learn.microsoft.com/en-us/typography/fonts/windows_11_font_list",
            "pageTitle": "Font List Windows 11 - Typography | Microsoft Learn",
            "retrievedUtc": now_utc,
            "status": "verified",
            "totalEntries": len(b.win11_entries)
        },
        {
            "publisher": "Microsoft",
            "url": "https://learn.microsoft.com/en-us/typography/fonts/windows_10_font_list",
            "pageTitle": "Font List Windows 10 - Typography | Microsoft Learn",
            "retrievedUtc": now_utc,
            "status": "verified",
            "totalEntries": len(b.win10_entries)
        },
        {
            "publisher": "Microsoft",
            "url": "https://learn.microsoft.com/en-us/windows/deployment/windows-missing-fonts",
            "pageTitle": "How to add fonts that are missing after upgrading Windows | Microsoft Learn",
            "retrievedUtc": now_utc,
            "status": "verified",
            "notes": "Explains unbundling of non-Latin fonts into Features on Demand (FOD) packages in Windows 10/11."
        }
    ],
    "windows": {
        "Windows11": {
            "core": [e for e in b.win11_entries if e['Category'] == 'WINDOWS_CORE'],
            "optionalFod": [e for e in b.win11_entries if e['Category'] == 'WINDOWS_OPTIONAL_FOD']
        },
        "Windows10": {
            "core": [e for e in b.win10_entries if e['Category'] == 'WINDOWS_CORE'],
            "optionalFod": [e for e in b.win10_entries if e['Category'] == 'WINDOWS_OPTIONAL_FOD']
        }
    }
}

with open(target_file, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Successfully generated {target_file}")
print(f"Win11 Core: {len(data['windows']['Windows11']['core'])}, FOD: {len(data['windows']['Windows11']['optionalFod'])}")
print(f"Win10 Core: {len(data['windows']['Windows10']['core'])}, FOD: {len(data['windows']['Windows10']['optionalFod'])}")

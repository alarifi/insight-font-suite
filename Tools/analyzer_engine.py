import os
import sys
import json
import csv
import hashlib
import struct
import re
import winreg
from collections import defaultdict
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding='utf-8')

PROJECT_ROOT = r"E:\PortableApps\insight software\تبيت خطوط انسايت"
FONTS_DIR = os.path.join(PROJECT_ROOT, "Fonts")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "Reports")
DATA_DIR = os.path.join(PROJECT_ROOT, "Data")
STOCK_JSON = os.path.join(DATA_DIR, "WindowsStockFonts.json")

os.makedirs(REPORTS_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. Helper: Compute SHA-256
# -------------------------------------------------------------
def get_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(128 * 1024):
            h.update(chunk)
    return h.hexdigest()

# -------------------------------------------------------------
# 2. Version Parser Helper
# -------------------------------------------------------------
def parse_version_string(v_str):
    if not v_str:
        return None, "VERSION_UNPARSEABLE"
    # Find patterns like "Version 1.002", "1.23", "v2.0", "OTF 1.000;PS 001.000"
    m = re.search(r'(?:version|ver|v|otf|revision)?\s*([0-9]+(?:\.[0-9]+)+)', v_str, re.IGNORECASE)
    if m:
        v_num_str = m.group(1)
        try:
            parts = [int(p) for p in v_num_str.split('.')]
            return tuple(parts), f"Parsed: {v_num_str}"
        except Exception:
            pass
    # Try just integer version
    m2 = re.search(r'(?:version|ver|v)?\s*([0-9]+)', v_str, re.IGNORECASE)
    if m2:
        try:
            return (int(m2.group(1)),), f"Parsed: {m2.group(1)}"
        except Exception:
            pass
    return None, "VERSION_UNPARSEABLE"

# -------------------------------------------------------------
# 3. SFNT Font Metadata Parser
# -------------------------------------------------------------
def parse_sfnt_font(file_path):
    info = {
        "FamilyName": None,
        "TypographicFamily": None,
        "Subfamily": None,
        "TypographicSubfamily": None,
        "FullName": None,
        "PostScriptName": None,
        "UniqueIdentifier": None,
        "VersionString": None,
        "Manufacturer": None,
        "Designer": None,
        "Vendor": None,
        "Copyright": None,
        "LicenseDescription": None,
        "LicenseURL": None,
        "OutlineType": "Unknown",
        "VariableFontStatus": "Non-variable",
        "ParseStatus": "VALID_FONT",
        "Error": None
    }
    
    try:
        with open(file_path, 'rb') as f:
            header = f.read(12)
            if len(header) < 12:
                info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
                info["Error"] = "File too small (< 12 bytes)"
                return info
                
            sfnt_version, num_tables, _, _, _ = struct.unpack('>IHHHH', header)
            
            # Check sfnt signature
            # 0x00010000 = TrueType, 0x4F54544F = 'OTTO' (CFF OpenType), 0x74727565 = 'true', 0x74746366 = 'ttcf'
            if sfnt_version == 0x74746366:
                info["OutlineType"] = "Collection (TTC/OTC)"
                info["ParseStatus"] = "VALID_FONT"
                # For collection, read first font offset
                f.seek(12)
                num_fonts = struct.unpack('>I', f.read(4))[0]
                first_offset = struct.unpack('>I', f.read(4))[0]
                f.seek(first_offset)
                header = f.read(12)
                sfnt_version, num_tables, _, _, _ = struct.unpack('>IHHHH', header)
            elif sfnt_version == 0x00010000 or sfnt_version == 0x74727565:
                info["OutlineType"] = "TrueType outlines"
            elif sfnt_version == 0x4F54544F:
                info["OutlineType"] = "CFF OpenType outlines"
            else:
                info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
                info["Error"] = f"Invalid sfnt header: {hex(sfnt_version)}"
                return info
                
            tables = {}
            for _ in range(num_tables):
                rec = f.read(16)
                if len(rec) < 16:
                    break
                tag, checksum, offset, length = struct.unpack('>4sIII', rec)
                tag_str = tag.decode('latin1', 'ignore')
                tables[tag_str] = (offset, length)
                
            if 'glyf' in tables:
                info["OutlineType"] = "TrueType outlines (glyf)"
            elif 'CFF ' in tables:
                info["OutlineType"] = "CFF PostScript outlines"
            elif 'CFF2' in tables:
                info["OutlineType"] = "CFF2 PostScript outlines"
                
            if 'fvar' in tables:
                info["VariableFontStatus"] = "Variable Font (fvar)"
                
            # Read OS/2 table for Vendor ID
            if 'OS/2' in tables:
                os2_offset, os2_len = tables['OS/2']
                f.seek(os2_offset)
                os2_data = f.read(min(os2_len, 80))
                if len(os2_data) >= 62:
                    # achVendID is at offset 58..62
                    vend_id = os2_data[58:62].decode('latin1', 'ignore').strip()
                    info["Vendor"] = vend_id
                    
            # Read 'name' table
            if 'name' not in tables:
                info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
                info["Error"] = "Missing required 'name' table"
                return info
                
            name_offset, name_len = tables['name']
            f.seek(name_offset)
            name_data = f.read(name_len)
            if len(name_data) < 6:
                info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
                info["Error"] = "Name table too small"
                return info
                
            fmt, count, string_offset = struct.unpack('>HHH', name_data[:6])
            name_records = []
            for i in range(count):
                rec_start = 6 + i * 12
                if rec_start + 12 > len(name_data):
                    break
                plat_id, enc_id, lang_id, name_id, length, offset = struct.unpack('>HHHHHH', name_data[rec_start:rec_start+12])
                str_start = string_offset + offset
                str_bytes = name_data[str_start:str_start+length]
                name_records.append((plat_id, enc_id, lang_id, name_id, str_bytes))
                
            # Decoders: Prefer Windows Unicode (plat 3, enc 1 or 10)
            names = {}
            for plat_id, enc_id, lang_id, name_id, s_bytes in name_records:
                val = None
                if plat_id == 3 and enc_id in (1, 10):
                    try:
                        val = s_bytes.decode('utf-16-be')
                    except Exception:
                        val = None
                elif plat_id == 0: # Unicode
                    try:
                        val = s_bytes.decode('utf-16-be')
                    except Exception:
                        val = None
                elif plat_id == 1 and enc_id == 0: # Mac Roman
                    try:
                        val = s_bytes.decode('mac_roman')
                    except Exception:
                        val = None
                elif plat_id == 3 and enc_id == 0: # Symbol
                    try:
                        val = s_bytes.decode('utf-16-be')
                    except Exception:
                        val = None
                        
                if val:
                    val = val.strip()
                    # Store or override if platform 3
                    if name_id not in names or plat_id == 3:
                        names[name_id] = val
                        
            info["Copyright"] = names.get(0)
            info["FamilyName"] = names.get(1)
            info["Subfamily"] = names.get(2)
            info["UniqueIdentifier"] = names.get(3)
            info["FullName"] = names.get(4)
            info["VersionString"] = names.get(5)
            info["PostScriptName"] = names.get(6)
            info["Manufacturer"] = names.get(8)
            info["Designer"] = names.get(9)
            info["LicenseDescription"] = names.get(13)
            info["LicenseURL"] = names.get(14)
            info["TypographicFamily"] = names.get(16)
            info["TypographicSubfamily"] = names.get(17)
            
            # If FullName is missing, construct from Family + Subfamily
            if not info["FullName"] and info["FamilyName"]:
                info["FullName"] = f"{info['FamilyName']} {info['Subfamily'] or ''}".strip()
                
            if not info["FamilyName"] and not info["FullName"] and not info["PostScriptName"]:
                info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
                info["Error"] = "Name table contains no legible font identity"
                
    except Exception as e:
        info["ParseStatus"] = "CORRUPT_OR_UNREADABLE"
        info["Error"] = str(e)
        
    return info

# -------------------------------------------------------------
# 4. Legacy .FON Parser
# -------------------------------------------------------------
def parse_fon_file(file_path):
    res = {
        "SourcePath": file_path,
        "FileName": os.path.basename(file_path),
        "Format": "Windows Bitmap Font (.FON)",
        "Signature": "Unknown",
        "Description": "",
        "IsValid": False,
        "Notes": ""
    }
    try:
        with open(file_path, 'rb') as f:
            header = f.read(64)
            if len(header) >= 2 and header[:2] == b'MZ':
                # Check for PE or NE offset at 0x3C
                if len(header) >= 64:
                    e_lfanew = struct.unpack('<I', header[60:64])[0]
                    f.seek(e_lfanew)
                    sig = f.read(4)
                    if len(sig) >= 2:
                        if sig[:2] == b'NE':
                            res["Signature"] = "16-bit New Executable (NE)"
                            res["IsValid"] = True
                            res["Notes"] = "Legacy 16-bit Windows 3.1/Sakhr raster font library"
                        elif sig[:2] == b'PE':
                            res["Signature"] = "32-bit Portable Executable (PE)"
                            res["IsValid"] = True
                            res["Notes"] = "32-bit Windows raster font resource DLL"
                        else:
                            res["Signature"] = f"MZ with header: {sig[:2]}"
            else:
                res["Notes"] = "Not a standard MZ/NE/PE font container"
    except Exception as e:
        res["Notes"] = f"Error reading: {e}"
    return res

print("Analyzer engine initialized successfully.")

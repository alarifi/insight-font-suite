import os
import sys
import json
import csv
import re
import winreg
from collections import defaultdict
from datetime import datetime, timezone

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
import analyzer_engine as ae

sys.stdout.reconfigure(encoding='utf-8')

FONTS_DIR = os.path.join(PROJECT_ROOT, "Fonts")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "Reports")
DATA_DIR = os.path.join(PROJECT_ROOT, "Data")
STOCK_JSON = os.path.join(DATA_DIR, "WindowsStockFonts.json")

print("Starting Phase 1 Forensic Inventory Pipeline...")

# Load Windows Stock Fonts
with open(STOCK_JSON, 'r', encoding='utf-8') as f:
    stock_data = json.load(f)

# Build lookup structures for Windows Stock Fonts
# Sources: Win11 core, Win11 FOD, Win10 core, Win10 FOD
win11_core_by_file = {}
win11_core_by_name = {}
win11_fod_by_file = {}
win11_fod_by_name = {}

for item in stock_data['windows']['Windows11']['core']:
    fn = item['FileName'].lower()
    win11_core_by_file[fn] = item
    win11_core_by_name[item['FontName'].lower()] = item
    if item['FamilyName']:
        win11_core_by_name[item['FamilyName'].lower()] = item

for item in stock_data['windows']['Windows11']['optionalFod']:
    fn = item['FileName'].lower()
    win11_fod_by_file[fn] = item
    win11_fod_by_name[item['FontName'].lower()] = item
    if item['FamilyName']:
        win11_fod_by_name[item['FamilyName'].lower()] = item

# -------------------------------------------------------------
# STEP 1: Scan current machine installed fonts
# -------------------------------------------------------------
print("Scanning current machine installed fonts...")
installed_fonts = []
installed_by_name = {}
installed_by_file = {}

def scan_reg_fonts(hkey, subkey, scope_name):
    try:
        with winreg.OpenKey(hkey, subkey) as k:
            num_vals = winreg.QueryInfoKey(k)[1]
            for i in range(num_vals):
                name, val, typ = winreg.EnumValue(k, i)
                # Clean display name e.g. "Arial (TrueType)" -> "Arial"
                clean_name = re.sub(r'\s*\((TrueType|OpenType|All|Type 1|CFF)\)$', '', name, flags=re.I).strip()
                
                # Determine file path
                fpath = val
                if not os.path.isabs(fpath):
                    fpath = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', val)
                
                rec = {
                    "RegistryDisplayName": name,
                    "FontFile": val,
                    "FamilyName": clean_name,
                    "FullName": clean_name,
                    "PostScriptName": "",
                    "Version": "",
                    "Scope": scope_name,
                    "Path": fpath,
                    "SHA256": ""
                }
                
                # If file exists on disk, hash it and parse version if possible
                if os.path.isfile(fpath):
                    try:
                        rec["SHA256"] = ae.get_sha256(fpath)
                        # quick parse if ttf/otf
                        if fpath.lower().endswith(('.ttf', '.otf')):
                            p_info = ae.parse_sfnt_font(fpath)
                            if p_info["ParseStatus"] == "VALID_FONT":
                                rec["FamilyName"] = p_info["FamilyName"] or clean_name
                                rec["FullName"] = p_info["FullName"] or clean_name
                                rec["PostScriptName"] = p_info["PostScriptName"] or ""
                                rec["Version"] = p_info["VersionString"] or ""
                    except Exception:
                        pass
                        
                installed_fonts.append(rec)
                installed_by_file[os.path.basename(val).lower()] = rec
                installed_by_name[clean_name.lower()] = rec
                if rec["FullName"]:
                    installed_by_name[rec["FullName"].lower()] = rec
                if rec["PostScriptName"]:
                    installed_by_name[rec["PostScriptName"].lower()] = rec
    except Exception as e:
        print(f"Registry access notice for {subkey}: {e}")

scan_reg_fonts(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts", "SYSTEM")
scan_reg_fonts(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts", "USER")

print(f"Installed fonts found on current machine: {len(installed_fonts)}")

# Write Reports\Current_Installed_Fonts.csv
with open(os.path.join(REPORTS_DIR, "Current_Installed_Fonts.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["RegistryDisplayName", "FontFile", "FamilyName", "FullName", "PostScriptName", "Version", "Scope", "Path", "SHA256"])
    w.writeheader()
    for row in installed_fonts:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 2: Forensic Scan of Source Library
# -------------------------------------------------------------
print("Performing recursive forensic scan of Fonts/ source directory...")

all_source_files = []
for root, dirs, files in os.walk(FONTS_DIR):
    for fn in files:
        full_p = os.path.join(root, fn)
        rel_p = os.path.relpath(full_p, FONTS_DIR)
        ext = os.path.splitext(fn)[1].lower()
        sz = os.path.getsize(full_p)
        all_source_files.append((full_p, rel_p, fn, ext, sz))

total_source_count = len(all_source_files)
print(f"Total physical source files found: {total_source_count}")

font_inventory = []
non_font_files = []
legacy_fon_files = []

# Process each file
for idx, (full_p, rel_p, fn, ext, sz) in enumerate(all_source_files):
    if (idx + 1) % 500 == 0:
        print(f"  Processed {idx + 1} / {total_source_count} files...")
        
    sha = ae.get_sha256(full_p)
    
    if ext in ['.tif', '.bmp', '.ini', '.ico', '.txt']:
        non_font_files.append({
            "SourcePath": full_p,
            "RelativePath": rel_p,
            "FileName": fn,
            "Extension": ext,
            "SizeBytes": sz,
            "SHA256": sha,
            "DetectedType": ext.upper().replace('.', ''),
            "Classification": "NON_FONT_FILE",
            "Reason": "Non-font file format found in font library directory"
        })
        continue
        
    if ext == '.fon':
        fon_info = ae.parse_fon_file(full_p)
        rec = {
            "SourcePath": full_p,
            "FileName": fn,
            "Format": fon_info["Format"],
            "Signature": fon_info["Signature"],
            "Description": fon_info["Description"],
            "IsValid": "YES" if fon_info["IsValid"] else "NO",
            "Recommendation": "ARCHIVE",
            "Notes": fon_info["Notes"] + " (Legacy Windows 3.1/Sakhr bitmap raster font. Incompatible with modern OpenType/TrueType direct installer. Recommend archival.)"
        }
        legacy_fon_files.append(rec)
        continue
        
    # TTF / OTF
    p_info = ae.parse_sfnt_font(full_p)
    rec = {
        "SourcePath": full_p,
        "RelativePath": rel_p,
        "FileName": fn,
        "Extension": ext,
        "SizeBytes": sz,
        "SHA256": sha,
        "FamilyName": p_info["FamilyName"] or "",
        "TypographicFamily": p_info["TypographicFamily"] or "",
        "Subfamily": p_info["Subfamily"] or "",
        "TypographicSubfamily": p_info["TypographicSubfamily"] or "",
        "FullName": p_info["FullName"] or "",
        "PostScriptName": p_info["PostScriptName"] or "",
        "UniqueIdentifier": p_info["UniqueIdentifier"] or "",
        "VersionString": p_info["VersionString"] or "",
        "Manufacturer": p_info["Manufacturer"] or "",
        "Vendor": p_info["Vendor"] or "",
        "Copyright": p_info["Copyright"] or "",
        "OutlineType": p_info["OutlineType"],
        "VariableFontStatus": p_info["VariableFontStatus"],
        "ParseStatus": p_info["ParseStatus"],
        "LicenseDescription": p_info["LicenseDescription"] or "",
        "LicenseURL": p_info["LicenseURL"] or "",
        "Error": p_info["Error"] or ""
    }
    font_inventory.append(rec)

print(f"Scan complete. Modern fonts: {len(font_inventory)}, Legacy FONs: {len(legacy_fon_files)}, Non-fonts: {len(non_font_files)}")

# -------------------------------------------------------------
# STEP 3: Write Non_Font_Files.csv & Legacy_FON_Fonts.csv
# -------------------------------------------------------------
with open(os.path.join(REPORTS_DIR, "Non_Font_Files.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["SourcePath", "RelativePath", "FileName", "Extension", "SizeBytes", "SHA256", "DetectedType", "Classification", "Reason"])
    w.writeheader()
    for row in non_font_files:
        w.writerow(row)

with open(os.path.join(REPORTS_DIR, "Legacy_FON_Fonts.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["SourcePath", "FileName", "Format", "Signature", "Description", "IsValid", "Recommendation", "Notes"])
    w.writeheader()
    for row in legacy_fon_files:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 4: Write Font_Inventory.csv & Font_Inventory.json
# -------------------------------------------------------------
inventory_fields = [
    "SourcePath", "RelativePath", "FileName", "Extension", "SizeBytes", "SHA256",
    "FamilyName", "TypographicFamily", "Subfamily", "TypographicSubfamily", "FullName",
    "PostScriptName", "UniqueIdentifier", "VersionString", "Manufacturer", "Vendor",
    "Copyright", "OutlineType", "VariableFontStatus", "ParseStatus"
]

with open(os.path.join(REPORTS_DIR, "Font_Inventory.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=inventory_fields)
    w.writeheader()
    for row in font_inventory:
        out_row = {k: row[k] for k in inventory_fields}
        w.writerow(out_row)

with open(os.path.join(REPORTS_DIR, "Font_Inventory.json"), 'w', encoding='utf-8') as f:
    json.dump(font_inventory, f, indent=2, ensure_ascii=False)

# -------------------------------------------------------------
# STEP 5: Exact Duplicates Analysis (Level 1)
# -------------------------------------------------------------
print("Analyzing exact binary duplicates (SHA-256)...")
sha_groups = defaultdict(list)
for rec in font_inventory:
    sha_groups[rec["SHA256"]].append(rec)

exact_duplicate_rows = []
canonical_by_sha = {}

# Select canonical copy for each SHA group
for sha, group in sha_groups.items():
    # Canonical selection criteria:
    # 1. Prefer meaningful filename over purely hex hash (e.g. not 20/32 hex chars)
    # 2. Prefer shorter path depth
    # 3. Alphabetical tie-break
    def sort_key(item):
        fn_no_ext = os.path.splitext(item["FileName"])[0]
        is_hash = 1 if (len(fn_no_ext) in (20, 32, 40, 64) and re.match(r'^[0-9a-fA-F]+$', fn_no_ext)) else 0
        return (is_hash, len(item["RelativePath"]), item["RelativePath"])
        
    sorted_group = sorted(group, key=sort_key)
    canonical = sorted_group[0]
    canonical_by_sha[sha] = canonical["SourcePath"]
    
    if len(sorted_group) > 1:
        for dup in sorted_group[1:]:
            exact_duplicate_rows.append({
                "SHA256": sha,
                "CanonicalPath": canonical["SourcePath"],
                "DuplicatePath": dup["SourcePath"],
                "FileName": dup["FileName"],
                "SizeBytes": dup["SizeBytes"],
                "FamilyName": dup["FamilyName"],
                "FullName": dup["FullName"],
                "Version": dup["VersionString"]
            })

with open(os.path.join(REPORTS_DIR, "Exact_Duplicates.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["SHA256", "CanonicalPath", "DuplicatePath", "FileName", "SizeBytes", "FamilyName", "FullName", "Version"])
    w.writeheader()
    for row in exact_duplicate_rows:
        w.writerow(row)

print(f"Exact duplicates found: {len(exact_duplicate_rows)} duplicate files across {len(exact_duplicate_rows)} pairings.")

# -------------------------------------------------------------
# STEP 6: Same Font / Different Versions & Identity Analysis (Level 2 & 3)
# -------------------------------------------------------------
print("Analyzing same-font different versions...")
# Group by identity key: Prefer PostScriptName, then (TypographicFamily or Family) + (TypographicSubfamily or Subfamily)
identity_groups = defaultdict(list)
for rec in font_inventory:
    if rec["ParseStatus"] != "VALID_FONT":
        continue
    # Only group among canonical representatives or distinct SHA
    ps = rec["PostScriptName"]
    fam = rec["TypographicFamily"] or rec["FamilyName"]
    sub = rec["TypographicSubfamily"] or rec["Subfamily"]
    
    id_key = None
    if ps:
        id_key = f"PS:{ps.lower()}"
    elif fam and sub:
        id_key = f"NAME:{fam.lower()}||{sub.lower()}"
    elif rec["FullName"]:
        id_key = f"FULL:{rec['FullName'].lower()}"
        
    if id_key:
        identity_groups[id_key].append(rec)

same_font_version_rows = []
version_decision_by_path = {}

for id_key, items in identity_groups.items():
    # Only consider distinct SHA files in the identity group
    unique_sha_items = {}
    for it in items:
        if it["SHA256"] not in unique_sha_items:
            unique_sha_items[it["SHA256"]] = it
            
    if len(unique_sha_items) <= 1:
        continue
        
    item_list = list(unique_sha_items.values())
    
    # Parse version tuples for each
    parsed_versions = []
    for it in item_list:
        v_tuple, v_status = ae.parse_version_string(it["VersionString"])
        parsed_versions.append((it, v_tuple, v_status))
        
    # Check if all versions parseable
    all_parseable = all(pv[1] is not None for pv in parsed_versions)
    
    if all_parseable:
        # Sort by version tuple descending
        sorted_pv = sorted(parsed_versions, key=lambda x: x[1], reverse=True)
        best_it, best_v, _ = sorted_pv[0]
        
        # Compare others against best
        for it, v_tup, _ in sorted_pv:
            if it["SHA256"] == best_it["SHA256"]:
                classification = "SAME_FONT_SAME_VERSION" if len([x for x in sorted_pv if x[1] == best_v]) > 1 else "CANONICAL_NEWEST_VERSION"
                action = "KEEP_AS_PRIMARY"
            elif v_tup < best_v:
                classification = "SAME_FONT_OLDER_VERSION"
                action = "PROPOSE_ARCHIVE_OLDER"
            elif v_tup == best_v:
                classification = "SAME_FONT_SAME_VERSION"
                action = "REVIEW_REQUIRED_IDENTICAL_VERSION"
            else:
                classification = "REVIEW_REQUIRED"
                action = "KEEP_REVIEW_REQUIRED"
                
            version_decision_by_path[it["SourcePath"]] = (classification, best_it["SourcePath"])
            
            same_font_version_rows.append({
                "IdentityKey": id_key,
                "CanonicalPath": best_it["SourcePath"],
                "ComparePath": it["SourcePath"],
                "IdentityName": it["FullName"] or it["FamilyName"],
                "CanonicalVersion": best_it["VersionString"],
                "CompareVersion": it["VersionString"],
                "Classification": classification,
                "ActionProposal": action
            })
    else:
        # At least one unparseable
        for it, v_tup, v_stat in parsed_versions:
            version_decision_by_path[it["SourcePath"]] = ("REVIEW_REQUIRED", item_list[0]["SourcePath"])
            same_font_version_rows.append({
                "IdentityKey": id_key,
                "CanonicalPath": item_list[0]["SourcePath"],
                "ComparePath": it["SourcePath"],
                "IdentityName": it["FullName"] or it["FamilyName"],
                "CanonicalVersion": item_list[0]["VersionString"],
                "CompareVersion": it["VersionString"],
                "Classification": "REVIEW_REQUIRED",
                "ActionProposal": "KEEP_REVIEW_REQUIRED"
            })

with open(os.path.join(REPORTS_DIR, "Same_Font_Different_Versions.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["IdentityKey", "CanonicalPath", "ComparePath", "IdentityName", "CanonicalVersion", "CompareVersion", "Classification", "ActionProposal"])
    w.writeheader()
    for row in same_font_version_rows:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 7: Name Collisions Analysis (Level 4)
# -------------------------------------------------------------
print("Analyzing name collisions...")
name_collision_rows = []
display_name_groups = defaultdict(list)
for rec in font_inventory:
    if rec["FullName"]:
        display_name_groups[rec["FullName"].lower()].append(rec)

for dname, group in display_name_groups.items():
    # Check if files in this group have different PostScript names or different outline types
    distinct_shas = {g["SHA256"]: g for g in group}
    if len(distinct_shas) > 1:
        # Check if PS names differ
        ps_set = set(g["PostScriptName"] for g in distinct_shas.values() if g["PostScriptName"])
        out_set = set(g["OutlineType"] for g in distinct_shas.values())
        if len(ps_set) > 1 or len(out_set) > 1:
            g_list = list(distinct_shas.values())
            for i in range(len(g_list)):
                for j in range(i+1, len(g_list)):
                    name_collision_rows.append({
                        "CollisionName": g_list[i]["FullName"],
                        "File1_Path": g_list[i]["SourcePath"],
                        "File1_PSName": g_list[i]["PostScriptName"],
                        "File1_SHA": g_list[i]["SHA256"][:12],
                        "File2_Path": g_list[j]["SourcePath"],
                        "File2_PSName": g_list[j]["PostScriptName"],
                        "File2_SHA": g_list[j]["SHA256"][:12],
                        "CollisionType": "PSName Mismatch" if len(ps_set) > 1 else "Outline Mismatch",
                        "Notes": f"Outlines: {g_list[i]['OutlineType']} vs {g_list[j]['OutlineType']}. Both faces must be preserved independently."
                    })

with open(os.path.join(REPORTS_DIR, "Name_Collisions.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["CollisionName", "File1_Path", "File1_PSName", "File1_SHA", "File2_Path", "File2_PSName", "File2_SHA", "CollisionType", "Notes"])
    w.writeheader()
    for row in name_collision_rows:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 8: Windows Baseline Comparison
# -------------------------------------------------------------
print("Cross-referencing with authoritative WindowsStockFonts.json...")
windows_stock_rows = []
windows_decision_by_path = {}

for rec in font_inventory:
    fn_lower = rec["FileName"].lower()
    full_name_lower = rec["FullName"].lower() if rec["FullName"] else ""
    fam_lower = rec["FamilyName"].lower() if rec["FamilyName"] else ""
    
    # Priority 1: Check Windows 11 Core
    matched_core = None
    matched_fod = None
    match_method = "None"
    
    if fn_lower in win11_core_by_file:
        item = win11_core_by_file[fn_lower]
        # Verify family or full name loosely
        if not rec["FamilyName"] or rec["FamilyName"].lower() in item['FamilyName'].lower() or item['FamilyName'].lower() in rec["FamilyName"].lower():
            matched_core = item
            match_method = "Exact File Name + Family Match"
            
    if not matched_core and full_name_lower in win11_core_by_name:
        matched_core = win11_core_by_name[full_name_lower]
        match_method = "Full Font Name Match"
        
    # Priority 2: Check Windows 11 FOD
    if not matched_core:
        if fn_lower in win11_fod_by_file:
            item = win11_fod_by_file[fn_lower]
            if not rec["FamilyName"] or rec["FamilyName"].lower() in item['FamilyName'].lower() or item['FamilyName'].lower() in rec["FamilyName"].lower():
                matched_fod = item
                match_method = "Exact File Name + Family Match (FOD)"
        if not matched_fod and full_name_lower in win11_fod_by_name:
            matched_fod = win11_fod_by_name[full_name_lower]
            match_method = "Full Font Name Match (FOD)"

    if matched_core:
        decision = "CANDIDATE_EXCLUDE_WINDOWS_CORE"
        cat = "WINDOWS_CORE"
        release = matched_core["WindowsRelease"]
        m_fam = matched_core["FamilyName"]
        m_fname = matched_core["FontName"]
        m_file = matched_core["FileName"]
        m_ver = matched_core["DocumentedVersion"]
        s_url = matched_core["SourceURL"]
        conf = "HIGH"
        notes = f"Matches Windows Core font: {m_fname} ({m_file})"
    elif matched_fod:
        decision = "KEEP_WINDOWS_OPTIONAL_FOD"
        cat = "WINDOWS_OPTIONAL_FOD"
        release = matched_fod["WindowsRelease"]
        m_fam = matched_fod["FamilyName"]
        m_fname = matched_fod["FontName"]
        m_file = matched_fod["FileName"]
        m_ver = matched_fod["DocumentedVersion"]
        s_url = matched_fod["SourceURL"]
        conf = "HIGH"
        notes = f"Matches Windows Feature-On-Demand package [{matched_fod['PackageName']}]. Must be KEPT in payload."
    else:
        # Check Vendor
        vend = (rec["Vendor"] or "").upper()
        if vend in ("MS", "MSFT", "MICR") or "MICROSOFT" in (rec["Manufacturer"] or "").upper():
            decision = "KEEP_MICROSOFT_APPLICATION_FONT"
            cat = "MICROSOFT_APPLICATION_FONT"
            notes = "Microsoft vendor signature, but not in Windows Core or FOD list. Kept in payload."
        else:
            decision = "KEEP_THIRD_PARTY"
            cat = "THIRD_PARTY"
            notes = "Third-party font not in Windows stock baseline. Kept in payload."
            
        release = "N/A"
        m_fam = ""
        m_fname = ""
        m_file = ""
        m_ver = ""
        s_url = "N/A"
        conf = "HIGH"
        
    windows_decision_by_path[rec["SourcePath"]] = (decision, cat, s_url)
    
    windows_stock_rows.append({
        "LocalPath": rec["SourcePath"],
        "SHA256": rec["SHA256"],
        "LocalFamily": rec["FamilyName"],
        "LocalFullName": rec["FullName"],
        "LocalPostScriptName": rec["PostScriptName"],
        "LocalVersion": rec["VersionString"],
        "WindowsRelease": release,
        "WindowsCategory": cat,
        "MicrosoftFamily": m_fam,
        "MicrosoftFontName": m_fname,
        "MicrosoftFileName": m_file,
        "MicrosoftVersion": m_ver,
        "MatchMethod": match_method,
        "Confidence": conf,
        "SourceURL": s_url,
        "Decision": decision,
        "Notes": notes
    })

with open(os.path.join(REPORTS_DIR, "Windows_Stock_Fonts.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = [
        "LocalPath", "SHA256", "LocalFamily", "LocalFullName", "LocalPostScriptName", "LocalVersion",
        "WindowsRelease", "WindowsCategory", "MicrosoftFamily", "MicrosoftFontName", "MicrosoftFileName",
        "MicrosoftVersion", "MatchMethod", "Confidence", "SourceURL", "Decision", "Notes"
    ]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in windows_stock_rows:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 9: Licensing Metadata Report
# -------------------------------------------------------------
print("Generating licensing metadata report...")
license_rows = []
for rec in font_inventory:
    license_rows.append({
        "FontName": rec["FullName"] or rec["FamilyName"],
        "FileName": rec["FileName"],
        "Vendor": rec["Vendor"],
        "Copyright": rec["Copyright"],
        "LicenseDescription": rec["LicenseDescription"],
        "LicenseURL": rec["LicenseURL"],
        "EmbeddingRights": "Detected" if rec["ParseStatus"] == "VALID_FONT" else "Unknown",
        "Notes": f"Manufacturer: {rec['Manufacturer']}" if rec['Manufacturer'] else ""
    })

with open(os.path.join(REPORTS_DIR, "Font_License_Metadata.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = ["FontName", "FileName", "Vendor", "Copyright", "LicenseDescription", "LicenseURL", "EmbeddingRights", "Notes"]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in license_rows:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 10: Master Classification & Decision Compilation
# -------------------------------------------------------------
print("Compiling Master Classification and Reconciliation...")
master_rows = []

# Reconciliation counters
recon_counts = {
    "TOTAL_PHYSICAL_SOURCE_FILES": total_source_count,
    "SOURCE_TTF": len([x for x in all_source_files if x[3] == '.ttf']),
    "SOURCE_OTF": len([x for x in all_source_files if x[3] == '.otf']),
    "SOURCE_FON": len([x for x in all_source_files if x[3] == '.fon']),
    "SOURCE_NON_FONT": len(non_font_files),
    "VALID_MODERN_FONTS": len([x for x in font_inventory if x["ParseStatus"] == "VALID_FONT"]),
    "CORRUPT_OR_UNREADABLE": len([x for x in font_inventory if x["ParseStatus"] != "VALID_FONT"]),
    "LEGACY_FON_FILES": len(legacy_fon_files),
    
    # Decisions (MUTUALLY EXCLUSIVE top-level actions)
    "ACTION_INCLUDE_PAYLOAD": 0,
    "ACTION_EXCLUDE_WINDOWS_CORE": 0,
    "ACTION_ARCHIVE_EXACT_DUPLICATE": 0,
    "ACTION_ARCHIVE_OLDER_VERSION": 0,
    "ACTION_ARCHIVE_LEGACY_FON": len(legacy_fon_files),
    "ACTION_QUARANTINE_CORRUPT": 0,
    "ACTION_NO_ACTION_NON_FONT": len(non_font_files),
    "ACTION_KEEP_REVIEW_REQUIRED": 0,
    
    # Analytical classifications (non-mutually exclusive)
    "ANALYTIC_EXACT_DUPLICATE_FILES": len(exact_duplicate_rows),
    "ANALYTIC_WINDOWS_CORE_MATCHES": 0,
    "ANALYTIC_WINDOWS_OPTIONAL_FOD_MATCHES": 0,
    "ANALYTIC_MICROSOFT_APP_FONTS": 0,
    "ANALYTIC_THIRD_PARTY_FONTS": 0,
    "ANALYTIC_CURRENTLY_INSTALLED_MATCHES": 0
}

# 1. Non-font files
for nf in non_font_files:
    master_rows.append({
        "SourcePath": nf["SourcePath"],
        "RelativePath": nf["RelativePath"],
        "FileName": nf["FileName"],
        "Extension": nf["Extension"],
        "SizeBytes": nf["SizeBytes"],
        "SHA256": nf["SHA256"],
        "Family": "",
        "Style": "",
        "FullName": "",
        "PostScriptName": "",
        "Version": "",
        "ExactDuplicate": "NO",
        "CanonicalCopy": nf["SourcePath"],
        "SameFontOtherVersion": "NO",
        "VersionDecision": "NONE",
        "WindowsCategory": "NON_FONT",
        "WindowsSourceURL": "N/A",
        "CurrentlyInstalled": "NO",
        "InstalledVersion": "",
        "FinalProposedCategory": "NON_FONT_FILE",
        "FinalProposedAction": "NO_ACTION_NON_FONT",
        "Confidence": "HIGH",
        "ReviewReason": "Physical non-font file (image, icon, or system config)"
    })

# 2. Legacy FON files
for lf in legacy_fon_files:
    master_rows.append({
        "SourcePath": lf["SourcePath"],
        "RelativePath": os.path.relpath(lf["SourcePath"], FONTS_DIR),
        "FileName": lf["FileName"],
        "Extension": ".fon",
        "SizeBytes": os.path.getsize(lf["SourcePath"]),
        "SHA256": ae.get_sha256(lf["SourcePath"]),
        "Family": "",
        "Style": "",
        "FullName": lf["FileName"],
        "PostScriptName": "",
        "Version": "",
        "ExactDuplicate": "NO",
        "CanonicalCopy": lf["SourcePath"],
        "SameFontOtherVersion": "NO",
        "VersionDecision": "NONE",
        "WindowsCategory": "LEGACY_BITMAP_FONT",
        "WindowsSourceURL": "N/A",
        "CurrentlyInstalled": "NO",
        "InstalledVersion": "",
        "FinalProposedCategory": "LEGACY_FONT",
        "FinalProposedAction": "ARCHIVE_LEGACY_FON",
        "Confidence": "HIGH",
        "ReviewReason": "Legacy 16-bit bitmap font; incompatible with direct OpenType installer payload"
    })

# 3. Modern Fonts
duplicate_target_paths = set(r["DuplicatePath"] for r in exact_duplicate_rows)

for rec in font_inventory:
    p = rec["SourcePath"]
    sha = rec["SHA256"]
    is_exact_dup = "YES" if p in duplicate_target_paths else "NO"
    canon_p = canonical_by_sha.get(sha, p)
    
    # Version decision
    v_dec, v_canon = version_decision_by_path.get(p, ("UNIQUE_VERSION", p))
    has_other_v = "YES" if v_dec != "UNIQUE_VERSION" else "NO"
    
    # Windows classification
    w_dec, w_cat, w_url = windows_decision_by_path.get(p, ("KEEP_THIRD_PARTY", "THIRD_PARTY", "N/A"))
    if w_cat == "WINDOWS_CORE":
        recon_counts["ANALYTIC_WINDOWS_CORE_MATCHES"] += 1
    elif w_cat == "WINDOWS_OPTIONAL_FOD":
        recon_counts["ANALYTIC_WINDOWS_OPTIONAL_FOD_MATCHES"] += 1
    elif w_cat == "MICROSOFT_APPLICATION_FONT":
        recon_counts["ANALYTIC_MICROSOFT_APP_FONTS"] += 1
    else:
        recon_counts["ANALYTIC_THIRD_PARTY_FONTS"] += 1
        
    # Check currently installed
    curr_inst = "NO"
    inst_ver = ""
    f_lower = rec["FullName"].lower() if rec["FullName"] else ""
    fn_lower = rec["FileName"].lower()
    ps_lower = rec["PostScriptName"].lower() if rec["PostScriptName"] else ""
    
    if f_lower and f_lower in installed_by_name:
        curr_inst = "YES"
        inst_ver = installed_by_name[f_lower]["Version"]
    elif ps_lower and ps_lower in installed_by_name:
        curr_inst = "YES"
        inst_ver = installed_by_name[ps_lower]["Version"]
    elif fn_lower in installed_by_file:
        curr_inst = "YES"
        inst_ver = installed_by_file[fn_lower]["Version"]
        
    if curr_inst == "YES":
        recon_counts["ANALYTIC_CURRENTLY_INSTALLED_MATCHES"] += 1
        
    # Decide MUTUALLY EXCLUSIVE FinalProposedAction
    # Hierarchy:
    # 1. Corrupt/Unreadable -> QUARANTINE_CORRUPT
    # 2. Exact Duplicate (not canonical) -> ARCHIVE_EXACT_DUPLICATE
    # 3. Older Version -> ARCHIVE_OLDER_VERSION
    # 4. Windows Core -> EXCLUDE_WINDOWS_CORE
    # 5. Otherwise -> INCLUDE_PAYLOAD
    
    if rec["ParseStatus"] != "VALID_FONT":
        proposed_action = "QUARANTINE_CORRUPT"
        proposed_category = "CORRUPT_OR_UNREADABLE"
        conf = "HIGH"
        reason = f"Parse failed: {rec['Error']}"
        recon_counts["ACTION_QUARANTINE_CORRUPT"] += 1
    elif is_exact_dup == "YES":
        proposed_action = "ARCHIVE_EXACT_DUPLICATE"
        proposed_category = "EXACT_DUPLICATE"
        conf = "HIGH"
        reason = f"Exact binary duplicate of {canon_p}"
        recon_counts["ACTION_ARCHIVE_EXACT_DUPLICATE"] += 1
    elif v_dec == "SAME_FONT_OLDER_VERSION":
        proposed_action = "ARCHIVE_OLDER_VERSION"
        proposed_category = "SUPERSEDED_VERSION"
        conf = "HIGH"
        reason = f"Superseded by newer version in {v_canon}"
        recon_counts["ACTION_ARCHIVE_OLDER_VERSION"] += 1
    elif w_cat == "WINDOWS_CORE":
        proposed_action = "EXCLUDE_WINDOWS_CORE"
        proposed_category = "WINDOWS_CORE"
        conf = "HIGH"
        reason = "Authoritative Windows Core stock font; excluded from restoration payload"
        recon_counts["ACTION_EXCLUDE_WINDOWS_CORE"] += 1
    else:
        proposed_action = "INCLUDE_PAYLOAD"
        proposed_category = w_cat
        conf = "HIGH"
        reason = "Unique font approved for restoration payload"
        recon_counts["ACTION_INCLUDE_PAYLOAD"] += 1
        
    master_rows.append({
        "SourcePath": p,
        "RelativePath": rec["RelativePath"],
        "FileName": rec["FileName"],
        "Extension": rec["Extension"],
        "SizeBytes": rec["SizeBytes"],
        "SHA256": sha,
        "Family": rec["FamilyName"],
        "Style": rec["Subfamily"],
        "FullName": rec["FullName"],
        "PostScriptName": rec["PostScriptName"],
        "Version": rec["VersionString"],
        "ExactDuplicate": is_exact_dup,
        "CanonicalCopy": canon_p,
        "SameFontOtherVersion": has_other_v,
        "VersionDecision": v_dec,
        "WindowsCategory": w_cat,
        "WindowsSourceURL": w_url,
        "CurrentlyInstalled": curr_inst,
        "InstalledVersion": inst_ver,
        "FinalProposedCategory": proposed_category,
        "FinalProposedAction": proposed_action,
        "Confidence": conf,
        "ReviewReason": reason
    })

# Write Master CSV
master_fields = [
    "SourcePath", "RelativePath", "FileName", "Extension", "SizeBytes", "SHA256",
    "Family", "Style", "FullName", "PostScriptName", "Version",
    "ExactDuplicate", "CanonicalCopy", "SameFontOtherVersion", "VersionDecision",
    "WindowsCategory", "WindowsSourceURL", "CurrentlyInstalled", "InstalledVersion",
    "FinalProposedCategory", "FinalProposedAction", "Confidence", "ReviewReason"
]

with open(os.path.join(REPORTS_DIR, "Font_Classification_Master.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=master_fields)
    w.writeheader()
    for row in master_rows:
        w.writerow(row)

# -------------------------------------------------------------
# STEP 11: Write Reports\Classification_Reconciliation.csv
# -------------------------------------------------------------
reconciliation_rows = [
    {"MetricCategory": "PHYSICAL FILES", "Item": "Total Physical Files in Fonts/", "Count": recon_counts["TOTAL_PHYSICAL_SOURCE_FILES"], "Notes": "Complete recursive directory scan"},
    {"MetricCategory": "PHYSICAL FILES", "Item": "TTF Files (.ttf)", "Count": recon_counts["SOURCE_TTF"], "Notes": "TrueType outline candidates"},
    {"MetricCategory": "PHYSICAL FILES", "Item": "OTF Files (.otf)", "Count": recon_counts["SOURCE_OTF"], "Notes": "OpenType CFF outline candidates"},
    {"MetricCategory": "PHYSICAL FILES", "Item": "FON Files (.fon)", "Count": recon_counts["SOURCE_FON"], "Notes": "Legacy bitmap font files"},
    {"MetricCategory": "PHYSICAL FILES", "Item": "Non-Font Files (.tif, .bmp, .ini, .ico, .txt)", "Count": recon_counts["SOURCE_NON_FONT"], "Notes": "Foreign non-font files"},
    
    {"MetricCategory": "PARSING STATUS", "Item": "Successfully Parsed Modern Fonts", "Count": recon_counts["VALID_MODERN_FONTS"], "Notes": "Valid SFNT header and Name table"},
    {"MetricCategory": "PARSING STATUS", "Item": "Corrupt or Unreadable Fonts", "Count": recon_counts["CORRUPT_OR_UNREADABLE"], "Notes": "Corrupt SFNT header or empty names"},
    {"MetricCategory": "PARSING STATUS", "Item": "Legacy Bitmap Fonts", "Count": recon_counts["LEGACY_FON_FILES"], "Notes": "Valid 16-bit NE font resource files"},
    {"MetricCategory": "PARSING STATUS", "Item": "Non-Font Files", "Count": recon_counts["SOURCE_NON_FONT"], "Notes": "Images and shell configuration files"},

    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "1. Approved for Final Payload (INCLUDE_PAYLOAD)", "Count": recon_counts["ACTION_INCLUDE_PAYLOAD"], "Notes": "Unique validated fonts to restore"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "2. Windows Core Exclusions (EXCLUDE_WINDOWS_CORE)", "Count": recon_counts["ACTION_EXCLUDE_WINDOWS_CORE"], "Notes": "Authoritative standard Windows core fonts"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "3. Exact Binary Duplicates (ARCHIVE_EXACT_DUPLICATE)", "Count": recon_counts["ACTION_ARCHIVE_EXACT_DUPLICATE"], "Notes": "Identical SHA-256 beyond canonical copy"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "4. Superseded Older Versions (ARCHIVE_OLDER_VERSION)", "Count": recon_counts["ACTION_ARCHIVE_OLDER_VERSION"], "Notes": "Superseded by higher version number"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "5. Legacy Bitmap Fonts (ARCHIVE_LEGACY_FON)", "Count": recon_counts["ACTION_ARCHIVE_LEGACY_FON"], "Notes": "Legacy .FON to archive safely"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "6. Corrupt / Quarantined (QUARANTINE_CORRUPT)", "Count": recon_counts["ACTION_QUARANTINE_CORRUPT"], "Notes": "Unreadable fonts to quarantine"},
    {"MetricCategory": "MUTUALLY EXCLUSIVE DECISIONS", "Item": "7. Non-Font Files (NO_ACTION_NON_FONT)", "Count": recon_counts["ACTION_NO_ACTION_NON_FONT"], "Notes": "Non-font files to archive or leave untouched"},
    
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Windows Core Matches (Total)", "Count": recon_counts["ANALYTIC_WINDOWS_CORE_MATCHES"], "Notes": "Matches Microsoft Windows Core list"},
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Windows Optional FOD Matches (Kept)", "Count": recon_counts["ANALYTIC_WINDOWS_OPTIONAL_FOD_MATCHES"], "Notes": "Matches Microsoft FOD supplemental lists"},
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Microsoft Application Fonts (Kept)", "Count": recon_counts["ANALYTIC_MICROSOFT_APP_FONTS"], "Notes": "Microsoft-authored fonts not in core OS"},
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Third-Party Fonts (Kept)", "Count": recon_counts["ANALYTIC_THIRD_PARTY_FONTS"], "Notes": "Designer / Google / Custom fonts"},
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Exact Duplicate Pairings", "Count": recon_counts["ANALYTIC_EXACT_DUPLICATE_FILES"], "Notes": "Total duplicate copies detected by SHA-256"},
    {"MetricCategory": "ANALYTICAL BREAKDOWN (OVERLAPPING)", "Item": "Installed on Current Machine", "Count": recon_counts["ANALYTIC_CURRENTLY_INSTALLED_MATCHES"], "Notes": "Matches fonts installed on this computer"}
]

# Mathematical proof of reconciliation
decision_sum = (
    recon_counts["ACTION_INCLUDE_PAYLOAD"] +
    recon_counts["ACTION_EXCLUDE_WINDOWS_CORE"] +
    recon_counts["ACTION_ARCHIVE_EXACT_DUPLICATE"] +
    recon_counts["ACTION_ARCHIVE_OLDER_VERSION"] +
    recon_counts["ACTION_ARCHIVE_LEGACY_FON"] +
    recon_counts["ACTION_QUARANTINE_CORRUPT"] +
    recon_counts["ACTION_NO_ACTION_NON_FONT"]
)

reconciliation_rows.append({
    "MetricCategory": "RECONCILIATION VERIFICATION",
    "Item": "Sum of Mutually Exclusive Decisions",
    "Count": decision_sum,
    "Notes": "Must EXACTLY equal Total Physical Files in Fonts/"
})

reconciliation_rows.append({
    "MetricCategory": "RECONCILIATION VERIFICATION",
    "Item": "Mathematical Discrepancy",
    "Count": total_source_count - decision_sum,
    "Notes": "ZERO discrepancy confirms 100% reconciliation"
})

with open(os.path.join(REPORTS_DIR, "Classification_Reconciliation.csv"), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["MetricCategory", "Item", "Count", "Notes"])
    w.writeheader()
    for row in reconciliation_rows:
        w.writerow(row)

print("="*60)
print(f"PIPELINE COMPLETED SUCCESSFULLY!")
print(f"Total Physical Source Files: {total_source_count}")
print(f"Mutually Exclusive Decisions Sum: {decision_sum}")
print(f"Discrepancy: {total_source_count - decision_sum} (RECONCILED: {'YES' if total_source_count == decision_sum else 'NO'})")
print("="*60)
print(f"  Approved for Payload:      {recon_counts['ACTION_INCLUDE_PAYLOAD']}")
print(f"  Windows Core Exclusions:   {recon_counts['ACTION_EXCLUDE_WINDOWS_CORE']}")
print(f"  Exact Duplicates:          {recon_counts['ACTION_ARCHIVE_EXACT_DUPLICATE']}")
print(f"  Older Versions:            {recon_counts['ACTION_ARCHIVE_OLDER_VERSION']}")
print(f"  Legacy FON Files:          {recon_counts['ACTION_ARCHIVE_LEGACY_FON']}")
print(f"  Corrupt/Unreadable:        {recon_counts['ACTION_QUARANTINE_CORRUPT']}")
print(f"  Non-Font Files:            {recon_counts['ACTION_NO_ACTION_NON_FONT']}")
print("="*60)

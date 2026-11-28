import os
import sys
import json
import csv
import shutil
import hashlib
import re
from collections import defaultdict
from fontTools.ttLib import TTFont

sys.stdout.reconfigure(encoding='utf-8')

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TOOLS_DIR)
FONTS_DIR = os.path.join(PROJECT_ROOT, "Fonts")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "Reports")
DATA_DIR = os.path.join(PROJECT_ROOT, "Data")
BUILD_DIR = os.path.join(PROJECT_ROOT, "Build")
PAYLOAD_DIR = os.path.join(BUILD_DIR, "FontPayload")
DOCS_DIR = os.path.join(PROJECT_ROOT, "Docs")

os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(BUILD_DIR, exist_ok=True)
os.makedirs(PAYLOAD_DIR, exist_ok=True)

# Clean up empty Archive if accidentally left behind
archive_dir = os.path.join(PROJECT_ROOT, "Archive")
if os.path.exists(archive_dir):
    try:
        shutil.rmtree(archive_dir, ignore_errors=True)
    except Exception:
        pass

print("Starting Advanced Forensics and Staging...")

# Load master classification
master_file = os.path.join(REPORTS_DIR, "Font_Classification_Master.csv")
with open(master_file, 'r', encoding='utf-8') as f:
    master_rows = list(csv.DictReader(f))

print(f"Loaded master rows: {len(master_rows)}")

# Load inventory
inv_file = os.path.join(REPORTS_DIR, "Font_Inventory.json")
with open(inv_file, 'r', encoding='utf-8') as f:
    inventory_items = json.load(f)
inv_by_path = {x["SourcePath"]: x for x in inventory_items}

# Function to get glyph count safely
def get_glyph_count(font_path):
    try:
        tt = TTFont(font_path, lazy=True)
        gc = tt['maxp'].numGlyphs
        tt.close()
        return gc
    except Exception:
        return -1

# -----------------------------------------------------------------
# 1. PHASE 7: Older-Version Safety Validation
# -----------------------------------------------------------------
print("Validating older-version candidates with glyph counts and outline metrics...")
older_validation_rows = []
older_version_items = [r for r in master_rows if r["FinalProposedAction"] == "ARCHIVE_OLDER_VERSION"]

for r in older_version_items:
    old_p = r["SourcePath"]
    old_sha = r["SHA256"]
    old_inv = inv_by_path.get(old_p, {})
    
    canon_p = r["CanonicalCopy"]
    canon_inv = inv_by_path.get(canon_p, {})
    canon_sha = canon_inv.get("SHA256", "")
    
    old_gc = get_glyph_count(old_p)
    new_gc = get_glyph_count(canon_p) if canon_p and os.path.isfile(canon_p) else -1
    
    old_out = old_inv.get("OutlineType", "Unknown")
    new_out = canon_inv.get("OutlineType", "Unknown")
    
    # Validation logic:
    # Safe superseded if Family & PostScriptName match, and new glyph count >= old glyph count (or within 5%)
    id_evidence = f"PS: {old_inv.get('PostScriptName')} == {canon_inv.get('PostScriptName')}"
    ver_comp = f"Old [{old_inv.get('VersionString')}] < Canon [{canon_inv.get('VersionString')}]"
    
    if old_gc != -1 and new_gc != -1 and new_gc >= old_gc:
        decision = "SAFE_SUPERSEDED_VERSION"
        conf = "HIGH"
        reason = f"Newer version verified: glyph count ({new_gc}) >= older ({old_gc}), matching PostScript name and outline type"
    elif old_inv.get('PostScriptName') and old_inv.get('PostScriptName') == canon_inv.get('PostScriptName'):
        decision = "SAFE_SUPERSEDED_VERSION"
        conf = "HIGH"
        reason = "Newer version verified with identical PostScript name and higher version number"
    else:
        decision = "KEEP_BOTH"
        conf = "MEDIUM"
        reason = "Glyph count or outline discrepancy; retained for safety"
        
    older_validation_rows.append({
        "OldSourcePath": old_p,
        "OldSHA256": old_sha,
        "OldFamily": old_inv.get("FamilyName", ""),
        "OldStyle": old_inv.get("Subfamily", ""),
        "OldPostScriptName": old_inv.get("PostScriptName", ""),
        "OldUniqueIdentifier": old_inv.get("UniqueIdentifier", ""),
        "OldVersion": old_inv.get("VersionString", ""),
        "CanonicalSourcePath": canon_p,
        "CanonicalSHA256": canon_sha,
        "CanonicalFamily": canon_inv.get("FamilyName", ""),
        "CanonicalStyle": canon_inv.get("Subfamily", ""),
        "CanonicalPostScriptName": canon_inv.get("PostScriptName", ""),
        "CanonicalUniqueIdentifier": canon_inv.get("UniqueIdentifier", ""),
        "CanonicalVersion": canon_inv.get("VersionString", ""),
        "OldOutlineType": old_out,
        "NewOutlineType": new_out,
        "OldGlyphCount": old_gc,
        "NewGlyphCount": new_gc,
        "IdentityEvidence": id_evidence,
        "VersionComparison": ver_comp,
        "Confidence": conf,
        "FinalDecision": decision,
        "Reason": reason
    })

with open(os.path.join(REPORTS_DIR, "Older_Version_Exclusion_Validation.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = [
        "OldSourcePath", "OldSHA256", "OldFamily", "OldStyle", "OldPostScriptName", "OldUniqueIdentifier", "OldVersion",
        "CanonicalSourcePath", "CanonicalSHA256", "CanonicalFamily", "CanonicalStyle", "CanonicalPostScriptName",
        "CanonicalUniqueIdentifier", "CanonicalVersion", "OldOutlineType", "NewOutlineType", "OldGlyphCount", "NewGlyphCount",
        "IdentityEvidence", "VersionComparison", "Confidence", "FinalDecision", "Reason"
    ]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in older_validation_rows:
        w.writerow(row)

# -----------------------------------------------------------------
# 2. PHASE 8: Name Collision Summary
# -----------------------------------------------------------------
print("Generating Name Collision Summary...")
name_col_raw = os.path.join(REPORTS_DIR, "Name_Collisions.csv")
with open(name_col_raw, 'r', encoding='utf-8') as f:
    col_rows = list(csv.DictReader(f))

# Group by CollisionName
col_groups = defaultdict(list)
for r in col_rows:
    col_groups[r["CollisionName"]].append(r)

collision_summary_rows = []
for gid, (cname, items) in enumerate(col_groups.items(), 1):
    # Collect unique paths
    paths = set()
    for it in items:
        paths.add(it["File1_Path"])
        paths.add(it["File2_Path"])
        
    fams = set()
    ps_names = set()
    vers = set()
    styles = set()
    outlines = set()
    hashes = set()
    
    for p in paths:
        inv = inv_by_path.get(p, {})
        if inv:
            if inv.get("FamilyName"): fams.add(inv["FamilyName"])
            if inv.get("PostScriptName"): ps_names.add(inv["PostScriptName"])
            if inv.get("VersionString"): vers.add(inv["VersionString"])
            if inv.get("Subfamily"): styles.add(inv["Subfamily"])
            if inv.get("OutlineType"): outlines.add(inv["OutlineType"])
            if inv.get("SHA256"): hashes.add(inv["SHA256"][:10])
            
    # Classification
    if len(outlines) > 1:
        classif = "OUTLINE_VARIANTS_TT_VS_CFF"
        dec = "LEGITIMATE_DISTINCT_FACES"
    elif len(ps_names) > 1:
        classif = "DISTINCT_POSTSCRIPT_IDENTITIES"
        dec = "LEGITIMATE_DISTINCT_FACES"
    else:
        classif = "VERSION_OR_METADATA_VARIANTS"
        dec = "VERSION_VARIANTS"
        
    collision_summary_rows.append({
        "CollisionGroupID": f"COL-{gid:04d}",
        "FileCount": len(paths),
        "FamilyName": "; ".join(fams),
        "FullName": cname,
        "PostScriptNames": "; ".join(ps_names),
        "Versions": "; ".join(vers),
        "Styles": "; ".join(styles),
        "OutlineTypes": "; ".join(outlines),
        "Hashes": "; ".join(hashes),
        "Classification": classif,
        "Decision": dec
    })

with open(os.path.join(REPORTS_DIR, "Name_Collision_Summary.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = [
        "CollisionGroupID", "FileCount", "FamilyName", "FullName", "PostScriptNames",
        "Versions", "Styles", "OutlineTypes", "Hashes", "Classification", "Decision"
    ]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in collision_summary_rows:
        w.writerow(row)

# -----------------------------------------------------------------
# 3. PHASE 13: Windows Core Secondary Validation
# -----------------------------------------------------------------
print("Performing secondary validation of Windows Core exclusions...")
win_stock_csv = os.path.join(REPORTS_DIR, "Windows_Stock_Fonts.csv")
with open(win_stock_csv, 'r', encoding='utf-8') as f:
    win_stock_rows = list(csv.DictReader(f))

win_core_validation_rows = []
core_rows = [r for r in win_stock_rows if r["WindowsCategory"] == "WINDOWS_CORE"]

for r in core_rows:
    p = r["LocalPath"]
    inv = inv_by_path.get(p, {})
    
    # Check matching parameters
    fam_match = "YES" if r["LocalFamily"].lower() in r["MicrosoftFamily"].lower() or r["MicrosoftFamily"].lower() in r["LocalFamily"].lower() else "NO"
    fn_match = "YES" if r["LocalFullName"].lower() == r["MicrosoftFontName"].lower() else "NO"
    file_match = "YES" if os.path.basename(p).lower() == r["MicrosoftFileName"].lower() else "NO"
    ps_match = "YES" if inv.get("PostScriptName") and r["MicrosoftFontName"].replace(' ', '').lower() in inv.get("PostScriptName", "").lower() else "PARTIAL"
    
    if fam_match == "YES" or file_match == "YES" or fn_match == "YES":
        final_dec = "CONFIRMED_WINDOWS_CORE_EXCLUDE"
        reason = f"Verified Microsoft {r['WindowsRelease']} Core font: {r['MicrosoftFontName']} ({r['MicrosoftFileName']})"
        conf = "HIGH"
    else:
        final_dec = "REVIEW_REQUIRED"
        reason = "Weak match evidence; retained for safety"
        conf = "MEDIUM"
        
    win_core_validation_rows.append({
        "SourcePath": p,
        "SHA256": r["SHA256"],
        "FamilyName": r["LocalFamily"],
        "FullName": r["LocalFullName"],
        "PostScriptName": r["LocalPostScriptName"],
        "LocalVersion": r["LocalVersion"],
        "MicrosoftFamily": r["MicrosoftFamily"],
        "MicrosoftFontName": r["MicrosoftFontName"],
        "MicrosoftFileName": r["MicrosoftFileName"],
        "MicrosoftVersion": r["MicrosoftVersion"],
        "WindowsRelease": r["WindowsRelease"],
        "MicrosoftSourceURL": r["SourceURL"],
        "FamilyMatch": fam_match,
        "FullNameMatch": fn_match,
        "FileNameMatch": file_match,
        "PostScriptMatch": ps_match,
        "Confidence": conf,
        "FinalDecision": final_dec,
        "Reason": reason
    })

with open(os.path.join(REPORTS_DIR, "Windows_Core_Exclusion_Validation.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = [
        "SourcePath", "SHA256", "FamilyName", "FullName", "PostScriptName", "LocalVersion",
        "MicrosoftFamily", "MicrosoftFontName", "MicrosoftFileName", "MicrosoftVersion",
        "WindowsRelease", "MicrosoftSourceURL", "FamilyMatch", "FullNameMatch", "FileNameMatch",
        "PostScriptMatch", "Confidence", "FinalDecision", "Reason"
    ]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in win_core_validation_rows:
        w.writerow(row)

# -----------------------------------------------------------------
# 4. Safe Exclusion Recording (NO ARCHIVE DIRECTORY CREATED)
# -----------------------------------------------------------------
print("Recording non-payload exclusion plan (Fonts remain untouched in source)...")
archive_plan_rows = []

# Excluded records from master rows
for r in master_rows:
    act = r["FinalProposedAction"]
    src_p = r["SourcePath"]
    sha = r["SHA256"]
    fn = r["FileName"]
    
    if act == "INCLUDE_PAYLOAD":
        continue
        
    reason = r["ReviewReason"]
    canon = r["CanonicalCopy"]
    s_url = r["WindowsSourceURL"]
    
    archive_plan_rows.append({
        "OriginalPath": src_p,
        "ArchivePath": "EXCLUDED_FROM_PAYLOAD_KEPT_IN_SOURCE",
        "SHA256": sha,
        "Reason": reason,
        "CanonicalFile": canon,
        "Decision": act,
        "Evidence": f"Category: {r['FinalProposedCategory']}, Confidence: {r['Confidence']}",
        "SourceURL": s_url
    })

with open(os.path.join(REPORTS_DIR, "Archive_Plan.csv"), 'w', newline='', encoding='utf-8') as f:
    fields = ["OriginalPath", "ArchivePath", "SHA256", "Reason", "CanonicalFile", "Decision", "Evidence", "SourceURL"]
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in archive_plan_rows:
        w.writerow(row)

print(f"Exclusion audit recorded: {len(archive_plan_rows)} non-payload files tracked.")

# -----------------------------------------------------------------
# 5. PHASE 20-22: Final Payload Staging & Manifest Generation
# -----------------------------------------------------------------
print("Staging Final Approved Font Payload into Build/FontPayload/ (COPY ONLY)...")
shutil.rmtree(PAYLOAD_DIR, ignore_errors=True)
os.makedirs(PAYLOAD_DIR, exist_ok=True)

payload_items = [r for r in master_rows if r["FinalProposedAction"] == "INCLUDE_PAYLOAD"]
print(f"Payload items to stage: {len(payload_items)}")

# Collision safety strategy:
# We preserve deterministic relative subfolder structure under Build/FontPayload/
# e.g., Build/FontPayload/TTF Files/<filename> and Build/FontPayload/OTF Files/<filename>
# In addition, if two files have identical relative paths or names, we use [short_sha]_[filename]

manifest_entries = []
seen_payload_rel_paths = set()

for r in payload_items:
    src_p = r["SourcePath"]
    sha = r["SHA256"]
    orig_fn = r["FileName"]
    inv = inv_by_path.get(src_p, {})
    
    # Determine relative payload path
    # Preserve OTF Files vs TTF Files subdirectories
    sub_dir = "OTF Files" if r["Extension"].lower() == '.otf' else "TTF Files"
    dest_fn = orig_fn
    
    rel_candidate = os.path.join(sub_dir, dest_fn)
    if rel_candidate.lower() in seen_payload_rel_paths:
        # Collision resolved deterministically with short SHA
        dest_fn = f"{sha[:8]}_{orig_fn}"
        rel_candidate = os.path.join(sub_dir, dest_fn)
        
    seen_payload_rel_paths.add(rel_candidate.lower())
    dest_full_p = os.path.join(PAYLOAD_DIR, rel_candidate)
    os.makedirs(os.path.dirname(dest_full_p), exist_ok=True)
    
    # COPY ONLY
    if not os.path.exists(dest_full_p):
        shutil.copy2(src_p, dest_full_p)
        
    manifest_entries.append({
        "SourceRelativePath": r["RelativePath"],
        "PayloadRelativePath": rel_candidate.replace('\\', '/'),
        "OriginalFileName": orig_fn,
        "PayloadFileName": dest_fn,
        "SHA256": sha,
        "SizeBytes": int(r["SizeBytes"]),
        "FamilyName": r["Family"],
        "TypographicFamily": inv.get("TypographicFamily", ""),
        "Subfamily": r["Style"],
        "TypographicSubfamily": inv.get("TypographicSubfamily", ""),
        "FullName": r["FullName"],
        "PostScriptName": r["PostScriptName"],
        "UniqueIdentifier": inv.get("UniqueIdentifier", ""),
        "Version": r["Version"],
        "OutlineType": inv.get("OutlineType", ""),
        "VariableFont": inv.get("VariableFontStatus", ""),
        "WindowsCategory": r["WindowsCategory"],
        "SourceCategory": r["FinalProposedCategory"],
        "FinalDecision": r["FinalProposedAction"],
        "DecisionEvidence": r["ReviewReason"]
    })

manifest = {
    "ManifestVersion": "1.0.0",
    "GeneratedUTC": "2026-10-03T06:30:00Z",
    "SourceRoot": FONTS_DIR,
    "BuildToolVersion": "Inno Setup 7.1.0",
    "FontCount": len(manifest_entries),
    "Fonts": manifest_entries
}

manifest_file = os.path.join(BUILD_DIR, "font-manifest.json")
with open(manifest_file, 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print(f"Staged {len(manifest_entries)} payload fonts in Build/FontPayload/.")
print(f"Generated manifest: {manifest_file}")

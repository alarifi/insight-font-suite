import os
import sys
import re
import csv
import hashlib
from collections import defaultdict
from fontTools import ttLib

PROJECT_ROOT = r"E:\PortableApps\insight software\تبيت خطوط انسايت"
FONTS_DIR = os.path.join(PROJECT_ROOT, "Fonts")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "Reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

sys.stdout.reconfigure(encoding='utf-8')

def sanitize_filename(name):
    name = re.sub(r'^[^\w\d\u0600-\u06FF\(\)]+', '', name)
    cleaned = re.sub(r'[\\/*?:"<>|]', '', name)
    cleaned = "".join(c for c in cleaned if c.isprintable())
    cleaned = cleaned.strip(". ")
    return cleaned

def get_font_metadata(font_path):
    try:
        tt = ttLib.TTFont(font_path, fontNumber=0, lazy=True)
        name_table = tt.get('name')
        if not name_table:
            return None
        
        full_name = None
        family_name = None
        subfamily_name = None
        ps_name = None
        version = None
        
        for record in name_table.names:
            name_id = record.nameID
            plat_id = record.platformID
            lang_id = record.langID
            
            try:
                text = record.toUnicode().strip()
            except Exception:
                continue
            if not text:
                continue
                
            if name_id == 4:
                if not full_name or (plat_id == 3 and lang_id == 0x409):
                    full_name = text
            elif name_id == 1:
                if not family_name or (plat_id == 3 and lang_id == 0x409):
                    family_name = text
            elif name_id == 2:
                if not subfamily_name or (plat_id == 3 and lang_id == 0x409):
                    subfamily_name = text
            elif name_id == 6:
                if not ps_name or (plat_id == 3 and lang_id == 0x409):
                    ps_name = text
            elif name_id == 5:
                if not version or (plat_id == 3 and lang_id == 0x409):
                    version = text
        
        tt.close()
        
        chosen = None
        if full_name:
            chosen = full_name
        elif family_name:
            if subfamily_name and subfamily_name.lower() not in ['regular', 'standard']:
                chosen = f"{family_name} {subfamily_name}"
            else:
                chosen = family_name
        elif ps_name:
            chosen = ps_name
            
        return {
            'chosen_name': sanitize_filename(chosen) if chosen else None,
            'full_name': full_name,
            'family_name': family_name,
            'subfamily_name': subfamily_name,
            'ps_name': ps_name,
            'version': version
        }
    except Exception as e:
        return None

print("============================================================")
print("  INSIGHT Font Suite - Canonical Renaming & Deduplication   ")
print("============================================================")

# 1. Collect all font files in Fonts\
all_files = []
for root, dirs, files in os.walk(FONTS_DIR):
    for f in files:
        if f.lower().endswith(('.ttf', '.otf')):
            all_files.append(os.path.join(root, f))

print(f"Total initial font files in Fonts\\: {len(all_files)}")

# 2. Compute SHA-256 and find exact binary duplicates
sha_map = defaultdict(list)
for p in all_files:
    h = hashlib.sha256()
    with open(p, 'rb') as fp:
        while chunk := fp.read(1024 * 1024):
            h.update(chunk)
    sha_map[h.hexdigest()].append(p)

hash_pattern = re.compile(r'^[0-9a-fA-F]{16,}\.(ttf|otf)$', re.IGNORECASE)
exact_deletions = []
dedup_csv_path = os.path.join(REPORTS_DIR, "Deduplication_Exact_Match.csv")

with open(dedup_csv_path, 'w', encoding='utf-8', newline='') as f_csv:
    writer = csv.writer(f_csv)
    writer.writerow(['SHA256', 'DeletedDuplicatePath', 'DeletedFileName', 'KeptCanonicalPath', 'KeptFileName', 'SizeBytes'])
    for sha, paths in sha_map.items():
        if len(paths) > 1:
            def sort_key(p):
                fn = os.path.basename(p)
                is_h = 1 if hash_pattern.match(fn) else 0
                return (is_h, len(fn), p)
            sorted_paths = sorted(paths, key=sort_key)
            canonical = sorted_paths[0]
            duplicates = sorted_paths[1:]
            for dup in duplicates:
                sz = os.path.getsize(dup)
                writer.writerow([sha, dup, os.path.basename(dup), canonical, os.path.basename(canonical), sz])
                exact_deletions.append((dup, canonical))

print(f"Exact binary duplicates identified: {len(exact_deletions)}")

# Delete exact binary duplicates
for dup_path, can_path in exact_deletions:
    if os.path.exists(dup_path):
        os.remove(dup_path)

print(f"Successfully deleted {len(exact_deletions)} exact duplicate files.")

# 3. Rename remaining hash and DOS names
remaining_files = []
for root, dirs, files in os.walk(FONTS_DIR):
    for f in files:
        if f.lower().endswith(('.ttf', '.otf')):
            remaining_files.append(os.path.join(root, f))

print(f"Remaining font files after deduplication: {len(remaining_files)}")

dos_pattern = re.compile(r'^[0-9A-Z_]{1,8}\.(TTF|OTF)$')
candidates_for_rename = []

for p in remaining_files:
    fn = os.path.basename(p)
    if hash_pattern.match(fn) or dos_pattern.match(fn):
        meta = get_font_metadata(p)
        if meta and meta['chosen_name']:
            candidates_for_rename.append((p, meta))

print(f"Candidate files with hash or DOS 8.3 names: {len(candidates_for_rename)}")

# Resolve target filenames to avoid collisions
dir_existing_lower = defaultdict(set)
for p in remaining_files:
    d = os.path.dirname(p)
    dir_existing_lower[d].add(os.path.basename(p).lower())

renamed_log = []
renamed_csv_path = os.path.join(REPORTS_DIR, "Renamed_Fonts_Audit.csv")

with open(renamed_csv_path, 'w', encoding='utf-8', newline='') as f_csv:
    writer = csv.writer(f_csv)
    writer.writerow(['OriginalPath', 'OriginalFileName', 'NewFileName', 'NewPath', 'FullName', 'FamilyName', 'PostScriptName'])
    
    for old_path, meta in candidates_for_rename:
        d = os.path.dirname(old_path)
        old_fn = os.path.basename(old_path)
        ext = os.path.splitext(old_fn)[1].lower()
        base_name = meta['chosen_name']
        
        target_fn = base_name + ext
        counter = 1
        
        while (target_fn.lower() in dir_existing_lower[d]) and (target_fn.lower() != old_fn.lower()):
            target_fn = f"{base_name} ({counter}){ext}"
            counter += 1
            
        if target_fn != old_fn:
            new_path = os.path.join(d, target_fn)
            dir_existing_lower[d].remove(old_fn.lower())
            dir_existing_lower[d].add(target_fn.lower())
            
            os.rename(old_path, new_path)
            renamed_log.append((old_fn, target_fn))
            writer.writerow([old_path, old_fn, target_fn, new_path, meta['full_name'], meta['family_name'], meta['ps_name']])

print(f"Successfully renamed {len(renamed_log)} files to their canonical, descriptive names.")
print(f"Detailed audit logs written to:")
print(f"  - {dedup_csv_path}")
print(f"  - {renamed_csv_path}")

print("============================================================")
print("  DEDUPLICATION & CANONICAL RENAMING COMPLETE!             ")
print("============================================================")

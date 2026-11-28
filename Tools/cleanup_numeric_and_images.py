import os
import shutil
import re
from fontTools import ttLib

PROJECT_ROOT = r"E:\PortableApps\insight software\تبيت خطوط انسايت"
TTF_DIR = os.path.join(PROJECT_ROOT, "Fonts", "TTF Files")
CALLIGRAPHY_DIR = os.path.join(PROJECT_ROOT, "Assets", "Calligraphy_Images")
DOCS_DIR = os.path.join(PROJECT_ROOT, "Docs")
os.makedirs(CALLIGRAPHY_DIR, exist_ok=True)

# 1. Rename numeric font files
numeric_files = [f for f in os.listdir(TTF_DIR) if re.match(r'^\d+\.ttf$', f, re.IGNORECASE)]
renamed_numeric = []

for fn in numeric_files:
    fp = os.path.join(TTF_DIR, fn)
    tt = ttLib.TTFont(fp, fontNumber=0, lazy=True)
    full = None
    fam = None
    subfam = None
    for r in tt['name'].names:
        if r.nameID == 4 and not full:
            try:
                full = r.toUnicode().strip()
                if r.platformID == 3 and r.langID == 0x409:
                    break
            except: pass
        elif r.nameID == 1 and not fam:
            try:
                fam = r.toUnicode().strip()
            except: pass
        elif r.nameID == 2 and not subfam:
            try:
                subfam = r.toUnicode().strip()
            except: pass
    tt.close()
    
    clean_name = full or f"{fam} {subfam}".strip() or fam
    # Clean up name if needed
    if 'Negreta' in clean_name:
        clean_name = clean_name.replace('Negreta', 'Bold')
    target_fn = f"{clean_name}.ttf"
    target_fp = os.path.join(TTF_DIR, target_fn)
    
    os.rename(fp, target_fp)
    renamed_numeric.append((fn, target_fn))
    print(f"Renamed: {fn:20} --> {target_fn}")

# 2. Rename ECMDL2.ttf if present
ecmdl = os.path.join(TTF_DIR, "ECMDL2.ttf")
if os.path.exists(ecmdl):
    target_ecmdl = os.path.join(TTF_DIR, "EC MDL2 Assets.ttf")
    if not os.path.exists(target_ecmdl):
        os.rename(ecmdl, target_ecmdl)
        print("Renamed: ECMDL2.ttf          --> EC MDL2 Assets.ttf")

# 3. Move non-font image files (TIF, BMP) to Assets\Calligraphy_Images\
moved_images = []
for f in os.listdir(TTF_DIR):
    ext = os.path.splitext(f)[1].lower()
    if ext in ['.tif', '.bmp']:
        src = os.path.join(TTF_DIR, f)
        dst = os.path.join(CALLIGRAPHY_DIR, f)
        shutil.move(src, dst)
        moved_images.append(f)

print(f"\nMoved {len(moved_images)} calligraphy image files (TIF/BMP) to {CALLIGRAPHY_DIR}:")
for f in moved_images[:10]:
    print(f"  Moved: {f}")

# 4. Move text file to Docs\
txt_file = os.path.join(TTF_DIR, "طريقة تركيب الخطوط.txt")
if os.path.exists(txt_file):
    dst_txt = os.path.join(DOCS_DIR, "طريقة تركيب الخطوط.txt")
    shutil.move(txt_file, dst_txt)
    print("\nMoved 'طريقة تركيب الخطوط.txt' to Docs\\")

print(f"\nDone! Renamed {len(renamed_numeric)} numeric fonts and organized image assets.")

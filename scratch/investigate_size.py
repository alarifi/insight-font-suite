import json, os

with open(r'Build\font-manifest.json', 'r', encoding='utf-8') as f:
    m = json.load(f)

fonts = m['Fonts']
fonts.sort(key=lambda x: x.get('SizeBytes', 0), reverse=True)

print(f'Total fonts: {len(fonts)}')
total_size = sum(x.get('SizeBytes', 0) for x in fonts)
print(f'Total payload size: {total_size / (1024*1024):.2f} MB ({total_size:,} bytes)')

print('\nTop 15 largest fonts in payload:')
for f in fonts[:15]:
    sz = f.get('SizeBytes', 0) / (1024*1024)
    print(f"  {f.get('PayloadFileName')}: {sz:.2f} MB, Family: {f.get('FamilyName')}")

# Now let's check git history of Tools/generate_inno_script.py to see what compression was set to previously!
import subprocess
git_exe = r'C:\Users\hamou\AppData\Local\GitHubDesktop\app-3.6.10\resources\app\git\cmd\git.exe'
res = subprocess.run([git_exe, 'log', '-p', '-n', '5', r'Tools\generate_inno_script.py'], capture_output=True, text=True, encoding='utf-8')
for line in res.stdout.splitlines():
    if 'compression=' in line.lower() or 'solid' in line.lower():
        print('Git history compression line:', line)

# Also check Docs/FINAL_BUILD_REPORT.md for what compression was used
with open(r'Docs\FINAL_BUILD_REPORT.md', 'r', encoding='utf-8') as f:
    lines = [l for l in f.readlines() if 'compression' in l.lower() or 'lzma' in l.lower()]
    print('\nIn FINAL_BUILD_REPORT.md:')
    for l in lines:
        print(' ', l.strip())

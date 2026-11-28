import json

with open(r'Build\font-manifest.json', 'r', encoding='utf-8') as f:
    m = json.load(f)

fonts = m['Fonts']
print('Current font count:', len(fonts))

# Check fonts that were renamed or newly staged
# Let's inspect Reports/Deduplication_Exact_Match.csv and Reports/Renamed_Fonts_Audit.csv
import os, csv
if os.path.exists(r'Reports\Renamed_Fonts_Audit.csv'):
    with open(r'Reports\Renamed_Fonts_Audit.csv', 'r', encoding='utf-8') as f:
        renamed = list(csv.DictReader(f))
        print('Total renamed fonts:', len(renamed))

# Let's look at all fonts > 2 MB in FontPayload
large_fonts = [f for f in fonts if f.get('SizeBytes', 0) > 2*1024*1024]
print(f'Fonts > 2 MB: {len(large_fonts)}')
for lf in large_fonts:
    print(f"  {lf.get('PayloadFileName')}: {lf.get('SizeBytes', 0)/(1024*1024):.2f} MB")

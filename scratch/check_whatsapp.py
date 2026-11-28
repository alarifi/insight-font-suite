import csv, os

reports = [
    r'Reports\Classification_Reconciliation.csv',
    r'Reports\Archive_Plan.csv',
    r'Reports\Font_Inventory.csv'
]

for r in reports:
    if os.path.exists(r):
        with open(r, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'whatsapp' in line.lower():
                    print(f'{r}: {line.strip()[:120]}')

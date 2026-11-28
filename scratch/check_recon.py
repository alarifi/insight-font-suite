import csv

# Let's inspect the exclusion report
with open(r'Reports\Classification_Reconciliation.csv', 'r', encoding='utf-8') as f:
    for row in csv.reader(f):
        print(row)

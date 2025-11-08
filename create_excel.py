"""
Create an Excel workbook `lounge_demand.xlsx` from the CSV outputs.
Requires `openpyxl` to be installed.

Usage: python create_excel.py [output_dir]
"""
import csv
import os
import sys
from openpyxl import Workbook

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_XLSX = os.path.join(BASE_DIR, 'lounge_demand.xlsx')
SCHEDULE = os.path.join(BASE_DIR, 'template_schedule.csv')
LOOKUP = os.path.join(BASE_DIR, 'lookup_table.csv')
SAMPLE_OUT = os.path.join(BASE_DIR, 'sample_output.csv')
PEAKS = os.path.join(BASE_DIR, 'peak_windows.csv')

wb = Workbook()
# sheet: lookup
ws1 = wb.active
ws1.title = 'lookup_table'
with open(LOOKUP, newline='', encoding='utf-8') as f:
    r = csv.reader(f)
    for row in r:
        ws1.append(row)
# sheet: schedule
ws2 = wb.create_sheet('schedule')
with open(SCHEDULE, newline='', encoding='utf-8') as f:
    r = csv.reader(f)
    for row in r:
        ws2.append(row)
# sheet: output
ws3 = wb.create_sheet('per_flight_estimates')
if os.path.exists(SAMPLE_OUT):
    with open(SAMPLE_OUT, newline='', encoding='utf-8') as f:
        r = csv.reader(f)
        for row in r:
            ws3.append(row)
# sheet: peaks
ws4 = wb.create_sheet('peak_windows')
if os.path.exists(PEAKS):
    with open(PEAKS, newline='', encoding='utf-8') as f:
        r = csv.reader(f)
        for row in r:
            ws4.append(row)

wb.save(OUT_XLSX)
print('Excel workbook written to', OUT_XLSX)

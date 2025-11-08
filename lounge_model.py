"""
Simple lounge eligibility model.
Reads a schedule CSV and a lookup_table CSV and writes an output CSV with estimated lounge-eligible passenger counts per tier.

Usage: python lounge_model.py [schedule_csv] [lookup_csv] [output_csv]
Defaults are: template_schedule.csv, lookup_table.csv, sample_output.csv

No external dependencies.
"""
import csv
import sys
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SCHEDULE_CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, 'template_schedule.csv')
LOOKUP_CSV = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, 'lookup_table.csv')
OUTPUT_CSV = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE_DIR, 'sample_output.csv')

# Load lookup table
lookup = {}
with open(LOOKUP_CSV, newline='', encoding='utf-8') as f:
    r = csv.DictReader(f)
    for row in r:
        cat = row['category']
        lookup[cat] = {
            't1': float(row['t1_pct']) / 100.0,
            't2': float(row['t2_pct']) / 100.0,
            't3': float(row['t3_pct']) / 100.0,
            'desc': row.get('description','')
        }


def time_modifiers(dep_time_str):
    """Return multipliers for (t1_t2_mul, t3_mul) given departure time string HH:MM"""
    try:
        t = datetime.strptime(dep_time_str.strip(), '%H:%M').time()
    except Exception:
        # if parsing fails, assume midday
        return 1.0, 1.0
    # early before 07:00
    if t < datetime.strptime('07:00','%H:%M').time():
        return 1.10, 1.05
    # evening 18:00 or later
    if t >= datetime.strptime('18:00','%H:%M').time():
        return 1.05, 1.02
    # midday
    return 1.0, 1.0


# Read schedule and compute
rows_out = []
summary = {'pax_total':0, 't1':0, 't2':0, 't3':0, 'eligible_total':0}
# we'll also collect per-flight departure minute and eligible pax for peak-window analysis
per_flight_peaks = []
with open(SCHEDULE_CSV, newline='', encoding='utf-8') as f:
    r = csv.DictReader(f)
    for row in r:
        flight = row.get('flight','')
        seats = int(float(row.get('seats',0)))
        load = float(row.get('load_factor',0.85))
        dep_time = row.get('dep_time','')
        category = row.get('category','')
        pax = int(round(seats * load))
        base = lookup.get(category)
        if base is None:
            # default conservative zeros
            t1_base = t2_base = t3_base = 0.0
        else:
            t1_base = base['t1']
            t2_base = base['t2']
            t3_base = base['t3']
        t12_mul, t3_mul = time_modifiers(dep_time)
        t1_pct_applied = t1_base * t12_mul
        t2_pct_applied = t2_base * t12_mul
        t3_pct_applied = t3_base * t3_mul
        t1_pax = int(round(pax * t1_pct_applied))
        t2_pax = int(round(pax * t2_pct_applied))
        t3_pax = int(round(pax * t3_pct_applied))
        eligible = t1_pax + t2_pax + t3_pax
        summary['pax_total'] += pax
        summary['t1'] += t1_pax
        summary['t2'] += t2_pax
        summary['t3'] += t3_pax
        summary['eligible_total'] += eligible
        # capture departure minute for peak window calculation
        dep_min = None
        try:
            dep_min = int(datetime.strptime(dep_time.strip(), '%H:%M').time().hour) * 60 + int(datetime.strptime(dep_time.strip(), '%H:%M').time().minute)
        except Exception:
            dep_min = None
        per_flight_peaks.append({'flight': flight, 'dep_min': dep_min, 't1': t1_pax, 't2': t2_pax, 't3': t3_pax, 'eligible': eligible})
        out = dict(row)
        out.update({
            'pax': pax,
            't1_pct_applied': round(t1_pct_applied*100,3),
            't2_pct_applied': round(t2_pct_applied*100,3),
            't3_pct_applied': round(t3_pct_applied*100,3),
            't1_pax': t1_pax,
            't2_pax': t2_pax,
            't3_pax': t3_pax,
            'eligible': eligible
        })
        rows_out.append(out)

# Write output CSV
fieldnames = list(rows_out[0].keys()) if rows_out else ['flight','pax','t1_pax','t2_pax','t3_pax','eligible']
with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in rows_out:
        w.writerow(r)

# Peak-window analysis: sliding 2-hour window with 30-minute step
PEAK_CSV = os.path.join(BASE_DIR, 'peak_windows.csv')
windows = []
if any(p['dep_min'] is not None for p in per_flight_peaks):
    # generate windows starting at 00:00, step 30 min
    for start in range(0, 24*60, 30):
        end = start + 120
        t1_sum = t2_sum = t3_sum = total_sum = 0
        for p in per_flight_peaks:
            if p['dep_min'] is None:
                continue
            if start <= p['dep_min'] < end:
                t1_sum += p['t1']
                t2_sum += p['t2']
                t3_sum += p['t3']
                total_sum += p['eligible']
        windows.append({'start': start, 'end': end, 't1': t1_sum, 't2': t2_sum, 't3': t3_sum, 'total': total_sum})
    # sort windows by total desc
    windows_sorted = sorted(windows, key=lambda x: x['total'], reverse=True)
    # write CSV of all windows and a top-5 summary
    with open(PEAK_CSV, 'w', newline='', encoding='utf-8') as f:
        fieldn = ['start_time','end_time','t1','t2','t3','total']
        w = csv.DictWriter(f, fieldnames=fieldn)
        w.writeheader()
        for wrow in windows:
            def m2t(m):
                hh = (m // 60) % 24
                mm = m % 60
                return f"{hh:02d}:{mm:02d}"
            w.writerow({'start_time': m2t(wrow['start']), 'end_time': m2t(wrow['end']% (24*60)), 't1': wrow['t1'], 't2': wrow['t2'], 't3': wrow['t3'], 'total': wrow['total']})
    # also print top 5
    print('\nTop 5 peak 2-hour windows:')
    for i, win in enumerate(windows_sorted[:5], start=1):
        hh = (win['start']//60)%24
        mm = win['start']%60
        hh2 = (win['end']//60)%24
        mm2 = win['end']%60
        print(f"{i}. {hh:02d}:{mm:02d}–{hh2:02d}:{mm2:02d} — total={win['total']} (T1={win['t1']}, T2={win['t2']}, T3={win['t3']})")
else:
    print('No valid departure times found for peak-window analysis.')

# Print brief summary
print('Processed schedule:', SCHEDULE_CSV)
print('Lookup table:', LOOKUP_CSV)
print('Output written to:', OUTPUT_CSV)
print('Total passengers in sample:', summary['pax_total'])
print('Estimated eligible: T1={t1}, T2={t2}, T3={t3}, TOTAL={tot} (%.1f%% of pax)'.format(t1=summary['t1'], t2=summary['t2'], t3=summary['t3'], tot=summary['eligible_total']) % (100.0*summary['eligible_total']/max(1,summary['pax_total'])))

# Also print per-tier share
if summary['pax_total']>0:
    print('Shares: T1: {:.2f}%, T2: {:.2f}%, T3: {:.2f}%'.format(100*summary['t1']/summary['pax_total'],100*summary['t2']/summary['pax_total'],100*summary['t3']/summary['pax_total']))
else:
    print('No passengers processed.')

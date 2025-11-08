Lounge Eligibility Lookup and Justification

This package contains the Lounge Eligibility Lookup and the modelling justification for British Airways Terminal 3 planning.

Files included in the ZIP:
- `lookup_table.csv` — base lookup percentages per category (Tier1/Tier2/Tier3) ready for use in a schedule model.
- `lounge_lookup_and_justification.md` — this document (rationale, assumptions, how to apply the lookup, caveats and suggested next steps).
- (Also available separately) `README.md` and `lounge_model.py` in the folder if you wish to run the model.

---

1) The lookup table (base percentages)

Category, Tier1 (Concorde Room) %, Tier2 (First Lounge) %, Tier3 (Club Lounge) %, Description
SH-EU,0.5,1.0,7.0,Short-haul Europe (business + commuter mix)
SH-LEIS,0.2,0.3,3.0,Short-haul leisure-heavy routes
LH-NA,3.0,5.0,25.0,Long-haul North America
LH-APAC,4.0,6.0,30.0,Long-haul Asia / Australasia
LH-MEAF,2.5,4.0,22.0,Long-haul Middle East & Africa
LH-PREMIUM,5.0,8.0,40.0,High premium share long-haul (corporate peaks)

Notes: these are mutually-exclusive percentages of total passengers on a flight who would typically be eligible for each tier. They are base values and may be adjusted with the time-of-day multipliers described below.

2) Time-of-day modifiers

- Early departures (before 07:00): Tier1 & Tier2 ×1.10; Tier3 ×1.05 (uplift to reflect higher business share).
- Midday departures (07:00–17:59): baseline (×1.00).
- Evening departures (18:00 onward): Tier1 & Tier2 ×1.05; Tier3 ×1.02 (slight uplift for late-business/leisure mix).

Application example: For a LH-NA flight with 255 passengers (300 seats × 0.85 load) departing at 06:30 (Early):
- Tier1 base 3.0% → applied 3.3% → 255 × 0.033 = ~8 passengers
- Tier2 base 5.0% → applied 5.5% → 255 × 0.055 = ~14 passengers
- Tier3 base 25.0% → applied 26.25% → 255 × 0.2625 = ~67 passengers

3) Rationale & assumptions (concise)

- Tier definitions:
  - Tier1 (Concorde Room): First-class passengers + top-tier loyalty (Oneworld Emerald / BA Gold) who would use the most exclusive space.
  - Tier2 (First Lounge): Remaining First-class passengers and top elites who use First-class lounge areas.
  - Tier3 (Club Lounge): Business-class passengers (Club World/Club Europe) and higher-tier elites (e.g., Sapphire/Gold) who commonly use Club lounges.

- Important modelling assumptions:
  - Percentages are applied to passengers, not seats. Passenger counts = seats × load_factor (default load factor 0.85 if missing).
  - Distribution is mutually exclusive — assign customers to their highest-preferred tier for capacity planning (to avoid double-counting).
  - Aircraft cabin configurations and presence/absence of First affect Tier1/Tier2 — if First is not present, reassign that share to Tier3 or apply fallback rules.
  - These percentages are planning estimates; calibrate with historical lounge-admission data where possible.

4) How to use (quick practical steps)

- Map each flight in your schedule to one of the categories (SH-EU, SH-LEIS, LH-NA, LH-APAC, LH-MEAF, LH-PREMIUM).
- For each flight: compute passengers = seats × load_factor.
- Apply time-of-day modifiers based on departure time.
- Multiply passengers by the applied Tier1/Tier2/Tier3 percentages to estimate lounge-eligible counts.
- Sum across flights for daily totals and use the provided `lounge_model.py` script to compute sliding 2-hour peak windows and create an Excel workbook.

5) Caveats and calibration guidance

- Concorde Room: Terminal 3 currently has no Concorde Room; the Tier1 estimates are hypothetical and intended for planning whether a Tier1 space would be justified in the future.
- Fallback behavior: If Tier1 is unavailable at a terminal, you can reassign Tier1 pax to Tier2/Tier3; a suggested split is 60% to Tier2 and 40% to Tier3 (tune with data).
- Aircraft-level detail: If you have aircraft type data, override Tier1/Tier2 base fractions for flights with no First cabin (set these to zero and reallocate to Tier3 proportionally).
- Membership growth: Trends in premium membership or network changes (e.g., adding premium-centric destinations or changing fleet) will shift these percentages; review annually or after major network/fleet changes.

6) Recommended next steps for BA Airport Planning

- Validate these base percentages against 3 months of historical lounge admissions by flight/destination to calibrate per-category multipliers.
- Run scenario analysis (Low / Base / High premium mixes) for projected schedules and compare peak windows.
- Use the `lounge_model.py` script included in this workspace to compute daily totals and sliding 2-hour peaks; output to Excel for stakeholder review.

Contact / support
If you want, I can:
- run this model on your full schedule (upload CSV/XLSX),
- add fallback reallocation logic for Tier1 when Concorde Room is not available,
- produce sensitivity scenarios and include the charts in the Excel workbook.


Generated on: 2025-11-08

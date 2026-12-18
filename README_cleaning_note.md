# Data cleaning note

**Dataset:** synthetic city bike-rental data (messy_data.csv), built to contain typical real-world problems.
**Files:** messy_data.csv (input), cleaned_data.csv (output), clean_data.py (reproduces everything).

## Decisions

1. Start: 312 rows, 7 columns.
2. Duplicates: removed 12 fully identical rows (kept first).
3. start_date: text -> datetime (day-first). Unparseable: 0.
4. station: trimmed and standardised case; 3 stations remain.
5. duration_min: text -> number; 'unknown' became missing.
6. duration_min: filled 18 missing with median (47); median is robust to outliers.
7. price: stripped '$', text -> float. Dropped 6 rows with no price (can't be guessed, core field).
8. member: Yes/Y/yes/No/N -> boolean. 54 blanks left as missing (not assumed).
9. rider_age: 5 impossible values (e.g. 999) set to missing.
10. rider_age: filled 25 missing with median (41).
11. End: 294 rows, 7 columns.

## Trade-offs
- Median fill keeps rows but shrinks variance; for modelling, flag imputed values instead.
- Dropping unpriced rows loses data but avoids invented money values.
- Final dtypes: rental_id=int64, start_date=datetime64[us], station=str, duration_min=int64, price=float64, member=boolean, rider_age=int64

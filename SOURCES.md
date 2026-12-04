
## Pause exposure dataset (Loops O, 4 Dec 2026)
data/processed/pause_exposure.csv, built by src/build_pause_exposure.py from
data/inventory/availability_calendar.csv and data/inventory/subscribers.csv.
Implements work log Loop I5 Rule 1: pause months divided by months from launch
to the last subscriber observation, by type (capacity, regulatory, restriction),
union of months across cities. Open ended events are counted to the window end
and flagged as upper bounds; a sold out report with no end date counts as its
start month only. Benin and Botswana launch months come from work log evidence
(Ecofin launch reporting, November 2023; Mmegi, August 2024) because
launches.csv marks both unverified. Tanzania excluded: category total only,
Starlink unlicensed there.

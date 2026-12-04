# Readiness score test: frozen form for the clean rerun

Written and committed before the Wave 3 rerun runs, 5 December 2026.
This file is the precommitment the original test never had.

## The score

One score per country: the simple average of five standardised inputs,
each measured strictly before that country's launch date (for not
launched countries, the latest available year):
1. GDP per person (World Bank).
2. Electricity access, percent of population (World Bank).
3. Internet use, percent of population (World Bank).
4. Account ownership, percent age 15 plus (Findex). The value must come
   from a Findex round dated before the launch year. For countries that
   launched in 2023 that means the 2021 round. If no pre launch Findex
   value exists for a country, the score is the average of the other
   four inputs and the missing input is printed.
5. Urban share, percent (World Bank).

Standardised: centred on the test sample mean, divided by the test
sample standard deviation. Equal weights. A country needs at least
four of five inputs.

Test sample: the 12 launched countries with verified status in
panel.csv plus Guinea, South Africa and Namibia as not launched.
Countries whose panel account value is post launch and for which no
pre launch Findex value is on file are scored on four inputs, as
above; the substitution is printed, never silent.

## Pass marks, fixed here

Separation: AUC of 0.70 or above, where AUC is the chance a randomly
picked launched country scores above a randomly picked not launched
country. 0.50 is a coin flip.
Timing: among launched countries, Spearman rank correlation between
score and launch date of minus 0.30 or stronger (higher score, earlier
launch).
The score passes only if both pass. If either fails, the readiness
score is retired in the synthesis, not repaired again.

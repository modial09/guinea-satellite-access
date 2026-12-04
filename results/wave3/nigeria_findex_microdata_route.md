# Nigeria payment basis: the Findex microdata route, Loops T, 5 December 2026

Working paper. Nothing here is final before the 08:12 gate.
Question from Loops S4: Nigeria's conversion is 3.50 percent on
any account ownership (63.3 percent) and 6.75 percent on mobile
money ownership only (32.8 percent), both Findex 2024 rates as
carried in the panel. A partial public narrowing exists in
principle in the Findex microdata: the overlap between mobile
money only holders and card holders. Can the public microdata
produce that cross tab, and what would it take?

## What exists, dated

The Global Findex 2025 individual level microdata are in the
World Bank Microdata Library as survey WLD_2024_FINDEX_v01_M,
an edited anonymised dataset for public distribution, version
dated 24 September 2025. Nigeria is included; the survey covers
about 1,000 adults per economy, nationally representative, age
15 and over. The public codebook lists the variables the cross
tab needs: account at a financial institution (account_fin),
mobile money account (account_mob), debit card ownership and
whether the card is in the respondent's own name, debit card use
for a purchase, credit card ownership, and use of a mobile phone
or the internet to pay from an account. Access is by free
registration on microdata.worldbank.org; no fee and no
institutional affiliation is required. That the route works is
proven in print: a November 2026 paper (International Journal of
Modern Science and Research Technology, DOI
10.67317/IJMSRT26NOV061) runs its whole Nigeria analysis on the
2025 Findex microdata, including the figure that only 8.8
percent of Nigerian adults without a financial institution
account use mobile money, which is the subsample this cross tab
lives in.

## What the microdata can and cannot produce

It can produce, with survey weights: among Nigerian adults who
hold a mobile money account but no financial institution
account, the share who own a debit card, and the share who used
a card or an account by phone or internet to make a payment.
That share moves the effective payment access rate off the
mobile money only bound and toward the middle of the 3.5 to 6.8
percent range, which is a real narrowing.

It cannot produce the exact overlap the extension named, for
two reasons. First, the Findex questionnaire has no virtual card
variable: its card questions describe a card connected to an
account at a financial institution. A fintech virtual dollar
card of the kind Starlink's own launch guidance pointed
Nigerians to may be reported as a debit card, reported as
nothing, or held by someone who also has a bank account; the
survey cannot separate these. Second, size: with about 1,000
Nigerian respondents and mobile money only holders a small
minority of them (mobile money is 32.8 percent and mostly
overlaps the banked; only 8.8 percent of the unbanked use it),
the cross tab rests on a subsample in the low tens of
respondents, so its confidence interval will be wide. It can
bound the effective rate; it cannot pinpoint it.

## What it would take

One free Microdata Library registration (a named person, not a
programme task tonight, following the same rule as the
Enterprise Survey route in Loops L), one download of
WLD_2024_FINDEX_v01_M, and a weighted cross tab of account_mob
and account_fin against the debit card ownership and card use
variables for Nigeria, with the subsample size and interval
printed. A few hours of work once the file is in hand. Until
then the print rule from Loops S4 stands unchanged: Nigeria is
quoted as 3.5 to 6.8 percent with the payment basis printed, or
not quoted at all. This route upgrades the range's lower half
from untestable to testable; it does not retire the range.

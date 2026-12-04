# Growth curve (diffusion) model: notes

Written 2026-12-04. Model code: src/models/diffusion.py. Tables:
results/diffusion/diffusion_fits.csv and results/diffusion/diffusion_residuals.csv.

## What the words mean

A growth curve is a formula that starts slow, speeds up as neighbours copy
neighbours, then levels off at a ceiling. Two curves were fitted to each
country's quarterly regulator subscriber counts.

The logistic curve has three numbers: the ceiling (the level the count
levels off at), the midpoint (the time, in years since launch, when the
count reaches half the ceiling) and the speed (how steeply the count climbs
around the midpoint).

The Bass model is a classic adoption formula. It also has a ceiling, called
the market size. Two effects drive it. The company push effect (the p
number) is adoption caused by the company itself: advertising, availability
and its own sales effort acting on people who have not yet adopted. The
copying effect (the q number) is adoption caused by people copying people
who already use the service.

Time in both curves is years since the launch date in
data/inventory/launches.csv. Launch dates for Kenya, Ghana and Zimbabwe are
month precision only in the source. A residual is actual subscribers minus
predicted subscribers, also shown as a percent of the actual count. A
negative residual is a shortfall: the count came in below the curve.

## The supply versus demand test

Some counts were taken while sign ups were paused or terminals were sold
out. A pause can hold a count below the path demand alone would have
produced. So each observation is flagged pause affected or open using
data/inventory/pauses.csv (the dated windows for Kenya and Nigeria, plus
the 25 October 2024 multi city sell out snapshot, which flags only the
first observation on or after that date in Kenya, Nigeria and Zimbabwe,
whose cities were named sold out). Where at least 4 open points exist, the
strong version fits each curve on open points only and then asks what the
curve expected during pause windows. Where fewer than 4 open points exist,
only the weaker version is possible: fit on all points and compare
residuals in pause windows against residuals in open windows. The weaker
version is weaker because the pause points themselves pull the fitted
curve down, which shrinks the very shortfall the test is looking for.

Verdict rule: mainly supply means the shortfall is concentrated in pause
windows, or the count fell inside a documented pause and rebounded when
the pause ended. Mainly demand means the shortfall shows up in open
windows too, where no pause can explain it.

## Standing warnings

Every ceiling below comes with this warning, and it is also printed on
every row of diffusion_fits.csv: ceilings fitted from 4 to 6 early points
are unstable. A ceiling is where the fitted formula happens to level off,
not a measured market size, and it can move a lot when one more quarter of
data arrives. Never quote a ceiling without this warning. Several fits put
a parameter exactly on its allowed bound, which means the data did not pin
that number down at all; those fits are flagged in the params_at_bound
column of diffusion_fits.csv.

Zimbabwe counts are the VSAT category: mostly Starlink but not Starlink
only. Never quote them as a pure Starlink count. Rwanda's last point
(30 June 2026) is labelled satellite subscriptions by the source, not
Starlink by name. Guinea and Guinea-Bissau are different countries, and
neither appears in the subscriber series fitted here.

All subscriber counts are from data/inventory/subscribers.csv (regulator
counts via scope section 5.1, recorded 2026-12-04). All pause windows are
from data/inventory/pauses.csv (scope section 5.4, recorded 2026-12-04).

No fit failed to converge. Every fit in diffusion_fits.csv has fit_status
converged, for the full sample fits, the test fits and the backtest fits.

## Nigeria: mainly supply

Series (NCC counts): 23,000 on 31 December 2023; 65,564 on 30 September
2024; 59,509 on 31 March 2025; 66,523 on 30 June 2025; 91,991 on
31 December 2025; 98,642 on 30 June 2026.

Evidence. Only 2 of the 6 points are open, because the nationwide sales
halt of November 2024 to June 2025 covers the two middle points and the
Lagos and Abuja sell out from about October 2025 covers the last two. So
only the weaker test runs. On its own it cannot separate supply from
demand: with the logistic curve the mean residual is minus 4.2 percent in
pause windows and minus 3.3 percent in open windows, and the two open
residuals are minus 29.7 percent and plus 23.1 percent, a scatter too wide
to read. The verdict rests on timing instead. The count fell by 6,055
subscribers (9.2 percent) between 30 September 2024 and 31 March 2025,
inside the documented nationwide halt, and then rose again once sales
resumed in mid 2025, reaching 91,991 by 31 December 2025. A fall timed to
a sales halt, followed by a rebound when sales reopen, is the supply
pattern. Confidence is modest, because the residual test itself is
inconclusive and because the last two points sit inside the Lagos and
Abuja sell out, so part of their path may still be supply held back.

Fit quality and ceilings (with the standing warning above): logistic
ceiling 121,001, fit error 13.2 percent mean absolute percent error; Bass
ceiling 262,025, fit error 12.5 percent. The two ceilings differ by more
than two to one, which is the instability warning made concrete.

Backtest (fit on the first 4 points, predict the last 2). Logistic:
actual minus predicted is plus 22,225 subscribers (plus 24.2 percent) at
31 December 2025 and plus 28,806 (plus 29.2 percent) at 30 June 2026;
mean absolute error 25,515 subscribers, mean absolute percent error
26.7 percent. Bass: plus 22,379 (plus 24.3 percent) and plus 28,844
(plus 29.2 percent); mean absolute error 25,612, mean absolute percent
error 26.8 percent. Both curves underpredict badly, because the training
window ends on 30 June 2025, in the middle of the halt, so the curves
learn a pause depressed path and miss the rebound.

## Kenya: mainly supply

Series (Communications Authority counts): 19,146 on 31 December 2024;
17,066 on 31 March 2025; 19,470 on 30 September 2025; 22,282 on
31 December 2025; 24,999 on 31 March 2026; 27,616 on 30 June 2026.

Evidence. The strong test runs here (4 open points), but for Kenya it
turns out to be uninformative, and that is reported rather than hidden.
Every open point comes after the freeze, so the open only fit has to
extrapolate backwards into the pause windows. It fits the 4 open points
almost exactly (logistic root mean square error 0.7 subscribers), which
with 3 parameters and 4 points is close to joining the dots, not proof of
a true path. Extrapolated backwards it predicts 11,799 subscribers at
31 December 2024 against an actual 19,146, so the pause points sit above
that curve, not below it: no shortfall shows up against this test. The
verdict rests on the raw timing, which is clear. The count fell by 2,080
subscribers (10.9 percent) between 31 December 2024 and 31 March 2025,
inside the documented Nairobi area sign up freeze of November 2024 to
June 2025, and by 30 September 2025, one quarter after the freeze ended,
it had rebounded past its pre freeze level to 19,470. A fall inside a
freeze and a rebound straight after it is the supply pattern.

Fit quality and ceilings (with the standing warning above): full sample
logistic ceiling 552,320, and that ceiling sits exactly on its allowed
upper bound, so the data did not pin it down; fit error 5.8 percent mean
absolute percent error. Full sample Bass ceiling 38,715, fit error
7.6 percent, with the copying effect on its lower bound. Two ceilings
this far apart cannot both be read as market sizes.

Backtest (fit on the first 4 points, predict the last 2). Logistic:
actual minus predicted is plus 2,680 subscribers (plus 10.7 percent) at
31 March 2026 and plus 4,254 (plus 15.4 percent) at 30 June 2026; mean
absolute error 3,467 subscribers, mean absolute percent error
13.1 percent. Bass: plus 3,360 (plus 13.4 percent) and plus 5,599
(plus 20.3 percent); mean absolute error 4,480, mean absolute percent
error 16.9 percent. The training window includes both freeze points, so
both curves learn a slower path than the open market then delivered.

## Ghana: no shortfall to classify

Series (NCA counts): 7,696 on 31 December 2024; 9,316 on 31 March 2025;
12,718 on 30 June 2025; 16,435 on 30 September 2025; 22,706 on
31 December 2025. No pause is documented for Ghana in pauses.csv, so all
5 points are open and there is no pause window for the supply test to
test. The count roughly tripled in one year and the logistic curve tracks
it closely (mean absolute percent error 2.7 percent; residuals between
minus 2.8 percent and plus 6.5 percent). There is no shortfall in the
open windows either, so the honest verdict is neither: no supply
shortfall and no demand shortfall is visible in this window. Demand was
not the binding limit on these numbers, and supply was never documented
as paused.

Ceilings (with the standing warning above): both curves put the ceiling
at 454,120, which is exactly the allowed upper bound of 20 times the
largest count. A ceiling on its bound is not an estimate; Ghana's growth
so far contains no information about where it levels off. Bass fit error
is worse (9.8 percent mean absolute percent error).

Backtest, labelled thin (fit on the first 3 points, predict the last 2).
Logistic: actual minus predicted is plus 116 subscribers (plus
0.7 percent) at 30 September 2025 and plus 1,626 (plus 7.2 percent) at
31 December 2025; mean absolute error 871, mean absolute percent error
3.9 percent. Bass: plus 1,420 (plus 8.6 percent) and plus 5,976 (plus
26.3 percent); mean absolute error 3,698, mean absolute percent error
17.5 percent. Three training points for a 3 parameter curve leaves no
room to spare, so these errors are labelled thin and carry little weight.

## Zimbabwe: no measurable shortfall, and the test is weak

Series (POTRAZ counts, VSAT category, mostly Starlink but not Starlink
only): 23,410 on 31 December 2024; 40,146 on 30 June 2025; 67,057 on
31 December 2025; 86,488 on 31 March 2026.

Evidence. Only the weaker test runs: the 25 October 2024 sell out
snapshot (Harare named sold out) flags the first point, leaving 3 open
points, too few for an open only fit. The logistic curve fits all 4
points closely (mean absolute percent error 0.5 percent) and the flagged
point's residual is only minus 0.7 percent, while the Bass curve misses
that same point by plus 36.1 percent, so the two curves do not even agree
on the sign. The first point also has no earlier point before it, so a
sell out dent at launch could not be seen in this series even if one
existed. The count grew fast in every window, pause flagged and open
alike. Verdict: neither supply nor demand shortfall is measurable here,
on weak evidence. Any reading is further limited because the VSAT
category includes providers other than Starlink, so part of this growth
may not be Starlink at all.

Ceilings (with the standing warning above): logistic 1,125,537; Bass
580,903. Both are far above the latest count of 86,488 and far apart
from each other. They show the shape of early explosive growth, not a
market size. No backtest was run for Zimbabwe: 4 points cannot spare a
training set and a test set.

## Rwanda: mainly demand, with a measurement caveat

Series (RURA counts): 3,448 on 31 December 2023; 4,503 on 31 March 2025;
4,489 on 30 June 2025; 4,002 on 30 June 2026. The last point is labelled
satellite subscriptions by the source, not Starlink by name.

Evidence. No pause is documented for Rwanda in pauses.csv, so all 4
points are open. The series is flat for over a year and then falls by 487
subscribers (10.8 percent) between 30 June 2025 and 30 June 2026, in an
open window where no pause can explain it. A shortfall that appears in
open windows is the demand pattern, so the verdict is mainly demand. Two
caveats. First, the falling point is the one whose label changed to
satellite subscriptions, so part of the fall could be a change in what
was counted, not people leaving. Second, both curves only ever rise, so
a falling count is outside what either formula can express; the logistic
fit leaves a minus 13.6 percent residual on the last point and the Bass
fit a mean open residual of minus 5.4 percent.

Ceilings (with the standing warning above): both curves give 4,728,
which sits on the allowed lower bound of 1.05 times the largest count.
That is the formula saying the series is already at its level, not a
measured market size. Fit errors: logistic 6.5 percent mean absolute
percent error, Bass 6.9 percent. No backtest was run for Rwanda: 4
points, all of them needed for the fit.

## What 4 to 6 points can and cannot support

What they can support. The direction and rough speed of early growth.
Whether a count fell inside a documented pause window and rebounded
after it, which is a timing fact about the raw counts and does not
depend on any curve. A rough sense of which curve shape tracks a series
better in sample, stated as fit error.

What they cannot support. A ceiling or market size: the ceilings above
range from a bound the data never moved off (Ghana, Rwanda) to two
curves disagreeing by more than two to one on the same series (Nigeria,
Kenya, Zimbabwe). A clean separation of supply from demand where most
points are pause affected (Nigeria has 2 open points out of 6) or where
all open points sit on one side of the pause (Kenya). Reliable forecasts:
the backtests miss by 13 to 27 percent in mean absolute percent error for
Kenya and Nigeria, on the two easiest countries to fit. Any reading of
the Bass p and q numbers as measured behaviour: several sit on their
bounds, and with this few points the company push effect and the copying
effect trade off against each other freely. One or two more years of
quarterly counts would change every one of these numbers, and the
ceilings most of all.

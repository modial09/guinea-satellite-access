# Precommitment: the Guinea-Bissau out of sample test, specified before the model exists

Written and committed on 25 November 2026, before the demand model in this project was fitted and before any backtest was run. This file was part of the first commit in this repository. Its purpose is simple: the test that can prove my method wrong is written down here, in advance, so that I cannot move the lines after I see the result.

## What I had already seen when I wrote this

Honesty about the order of work matters more than a clean story. Before this file existed, I checked that the data for this project exists at all. I confirmed that the Ookla quarterly files are published and complete for every quarter I need, and I counted tiles and tests for Guinea and for Guinea-Bissau in three quarters (the second and fourth quarters of 2025, fixed and mobile) to judge whether the test is feasible. Those counts are totals per country. I did not compute any ranking of areas, any growth comparison between areas, or any model output before writing this file. One total I could not avoid seeing is recorded in the verification log: fixed broadband activity in Guinea-Bissau was about flat between the launch quarter and the fourth quarter of 2025 at national level. That is one more reason the test below is written on the distribution of activity across areas, and on shares of national activity, and not on national totals.

## The event

Starlink began commercial service in Guinea-Bissau on 19 June 2025, after a provisional licence in December 2024 and final approval in April 2025. That launch is the event this test is built around. Guinea, which has no licensed launch, is the comparison country over the same window.

## The data freeze

The demand model may be fitted and tuned only on information that describes the world before the Guinea-Bissau launch. In practice that means:

- Ookla tile data from any quarter up to and including the first quarter of 2025, for features. The second quarter of 2025 is the launch quarter and is excluded from fitting and from both outcome windows.
- Population grids as published (the Meta and CIESIN 2020 estimates, cross checked against WorldPop), which describe settlement before the launch.
- World Bank Global Findex survey values for 2024, published in the 2025 edition, which describe ability to pay before the launch.
- Launch prices as published at the Guinea-Bissau launch in June 2025, used only in the design layer for Guinea, never as a fitting input for the backtest.

No post launch Ookla data from Guinea-Bissau may influence the model, its features, its tuning, or the choice of which areas enter the test, beyond the sufficiency rule stated below, which is computed on pre window and post window test counts alone and was fixed in this file.

## The units and the sufficiency rule

The units are the second level administrative areas of Guinea-Bissau (39 sectors in the geoBoundaries gbOpen file), each described by the tiles whose centres fall inside it. A unit enters the test only if it records at least 30 pooled tests (fixed and mobile combined) in the pre window and at least 30 pooled tests in the post window. Units below that line are listed by name in the test report and excluded, so that thin data cannot vote silently. If fewer than 20 units qualify, the Guinea-Bissau test is declared underpowered before it is run, in those words, and the fallback in the last section applies.

## The windows

- Pre window: the second, third and fourth quarters of 2024 and the first quarter of 2025.
- Post window: the third and fourth quarters of 2025 and the first and second quarters of 2026.
- The launch quarter, the second quarter of 2025, belongs to neither window.

## What the model predicts, and what counts as growth

The model produces one demand score per unit, from population, pre launch measured connectivity, and ability to pay indicators. The observed outcome for each unit is the change in its share of national pooled tests between the pre window and the post window. A second view, tests per thousand population in each window, is reported beside it. Growth in raw national totals is not the outcome, because growth in the habit of running speed tests would move totals without saying anything about where demand for access sits.

## The test statistics and the lines

Two statistics, both computed on the qualifying units, with the lines fixed here:

1. Spearman rank correlation between the model ranking of units and the observed ranking by share growth. The statistic passes if the correlation is at least 0.40 and the one sided p value is below 0.05. It fails if the correlation is below 0.20. Between those lines the result is reported as inconclusive, in that word.
2. Top quintile capture: the share of total positive share growth that falls in the units the model ranked in its top fifth. The statistic passes if capture is at least 35 percent, where picking areas at random would give about 20 percent. It fails below 25 percent. Between those lines the result is inconclusive.

The test as a whole is called a pass only if both statistics pass. It is called a fail if either statistic fails. Anything else is inconclusive, and the Guinea design is then published with that verdict attached and its claims cut to what the measurement layer alone supports.

## Guards against the explanations that could fool this test

Three rival explanations could make this test pass or fail for the wrong reason. Each has a guard fixed here.

First, incumbent networks grow too. Mobile operators expand coverage and people run more tests for reasons that have nothing to do with satellite entry. Guard: the same two statistics are computed for Guinea over the same windows, with a ranking from the same model form fitted on Guinea pre launch data. If the Guinea correlation comes within 0.10 of the Guinea-Bissau correlation, the Guinea-Bissau result is declared uninformative rather than passed, whatever its size, because the pattern then appears where no launch happened.

Second, satellite entry should show up mainly in fixed broadband, while general smartphone and network growth shows up mainly in mobile. Guard: both statistics are also computed on fixed tests alone and on mobile tests alone, and all three views are printed. If the fixed and mobile views point in opposite directions, the disagreement is reported in the headline of the test report, not in a footnote.

Third, Bissau is not Guinea-Bissau. The capital holds a large share of national activity and could carry the whole result for reasons of income and institutions that say nothing about the model. Guard: both statistics are reported with and without the Bissau autonomous sector, and a pass that exists only with Bissau included is described as exactly that.

A fourth discipline concerns new tiles. Tiles that appear after the launch in places that had none are described separately as the extensive margin. They are never mixed into the growth statistic, because a new tile can mean new access or only a new habit of testing, and this test does not get to choose the flattering reading.

## The fallback, declared in advance

If the sufficiency rule leaves fewer than 20 qualifying units in Guinea-Bissau, the same test, with the same statistics and the same lines, is run on Sierra Leone, which launched in June 2024 and offers more post launch quarters and a larger measured base. The windows shift to that launch: fitting on data up to the first quarter of 2024, the launch quarter excluded, outcomes over the four quarters from the third quarter of 2024. Declaring this fallback here, before any result exists, is what separates a designed response to thin data from a search for a country that flatters the model.

## Publication

The test result is published either way: in this repository, in the paper, and in any summary of the project that mentions the design for Guinea. If the test fails, the failure is reported with its numbers, and the project continues on its measurement layer and a redesigned model, with the redesign labelled as work done after a failed test.

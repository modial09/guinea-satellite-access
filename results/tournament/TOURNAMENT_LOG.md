# Tournament log

Run date: 4 December 2026. Code: src/models/tournament.py. Results table: results/tournament/tournament_results.csv, one row per variant actually run.

## What the words mean

A variant is one full set of settings run once. The funnel is a chain of filters that households pass in order: electricity, kit affordability, monthly affordability, payment access, seller access, capacity availability, installation confidence. The final pool is the number of households left after every filter. Tightness is the average across the five countries of the natural log of the pool divided by actual subscribers; a tighter model has a pool closer to reality from above. Leave one country out error means the model is rebuilt without one country, used to predict that country, and the squared errors on the log scale are averaged. Rank correlation (Spearman) compares two orderings of the 34 Guinea prefectures; 1.0 means the same order.

## Data and sources

Country inputs come from data/inventory/panel.csv, built from regulator subscriber counts, World Bank indicators at launch year, Global Findex 2024 account values, and Starlink price snapshots dated 16 June 2026 (Guinea-Bissau launch prices dated 19 June 2025). Latest subscriber counts used for scoring: Nigeria 98,642 (latest count dated 2026-06-30), Kenya 27,616 (latest count dated 2026-06-30), Ghana 22,706 (latest count dated 2025-12-31), Rwanda 4,002 (latest count dated 2026-06-30), Zimbabwe 86,488 (latest count dated 2026-03-31). Guinea prefecture inputs come from data/processed/guinea_demand_surface_by_prefecture.csv, built from Ookla speed test tiles and a 2020 population grid. Guinea and Guinea-Bissau are different countries and are never mixed in this tournament: Guinea appears only in family 3, Guinea-Bissau appears in no family here.

Two estimates are flagged. First, Rwanda has no price row in prices.csv, so its kit price is estimated as the median kit price of the other four countries (USD 388) and its monthly price as their median monthly price (USD 50.2); its kit burden in family 2 is estimated the same way, and its missing Lite plan flag in family 2 is coded as no Lite plan, the cautious reading. Second, capacity availability is held at 1.0 in every funnel variant because the inventory records sales pauses by country and date, not a household level capacity rate; the pauses still enter family 2 as the pause days predictor.

## Design

Family 1, funnel: exactly 120 variants. The full grid named in the brief holds thousands of combinations, so the design is structured. It starts from a central case (income adjustment 0.7, Gini 0.40, burden threshold 15 percent, monthly threshold 10 percent, base household size, account ownership payment filter, seller access 0.65, installation confidence 0.75). It then varies one factor at a time to every other level, runs a coarse factorial over the three most uncertain factors (income adjustment, Gini, and the burden threshold), runs two further factorials (monthly threshold by payment filter by seller access; household size by installation confidence by burden threshold), deduplicates, and fills in a fixed order from the income adjustment by Gini by burden by monthly threshold factorial until the count reaches exactly 120. The block each variant came from is recorded in its settings text in the results table.

Family 2, comparison: 11 named predictor sets times 3 estimators (ordinary least squares, ridge with shrinkage 1, ridge with shrinkage 10) times 2 samples (with Zimbabwe, without Zimbabwe), which gives 66 variants. Zimbabwe is tested both ways because its count comes from the regulator VSAT category, which is mostly Starlink but not Starlink only, and its adoption of about 5,100 per million people is far above the other four countries. Warning: with four or five countries and up to four predictors, these fits are fragile by construction; the error score is a comparison device, not proof.

Family 3, Guinea ranking: 14 weight combinations over four components, each scaled to run from 0 to 1: population (log scale), share of population in active tiles, unmet need (half from low tests per 1,000 people, half from low measured speed; a prefecture with no tests counts as fully unmet on speed), and fixed tests per 1,000 people.

## The honest count

Total variants actually run: 200. Split: funnel 120, comparison 66, Guinea ranking 14. The brief allowed up to 200; the count is 200 because the funnel design was fixed at exactly 120 by the brief, the comparison family is the full crossing of its named sets, estimators and samples (66, no more exist without inventing new sets), and the ranking family holds 14 pre named weight combinations. No variant was run twice and counted twice, and no planned variant was dropped silently: every run is one row of the results table.

## Family 1 result

Funnel variants killed by the falsification rule: 15 of 120. The rule: a variant dies if its final pool is smaller than actual subscribers in any one of Nigeria, Kenya, Ghana, Rwanda or Zimbabwe, because a pool smaller than reality is impossible. Survivors: 105. Killed variants stay in the results table with the country or countries that killed them named in the kill reason column.

## Best five overall

Scores use different units in each family, so a single ranking across families would be false precision. The best five are the two tightest surviving funnel variants, the two lowest error comparison variants, and the most stable Guinea ranking variant.

1. Variant F110: income adjustment 0.7, Gini 0.35, burden threshold 10 percent, monthly threshold 5 percent, household size multiplier 1.0, payment filter account, seller access 0.65, installation confidence 0.75. Tightness score 1.851 (lower is tighter).
2. Variant F112: income adjustment 0.7, Gini 0.35, burden threshold 15 percent, monthly threshold 5 percent, household size multiplier 1.0, payment filter account, seller access 0.65, installation confidence 0.75. Tightness score 1.851 (lower is tighter).
3. Variant C057: sample without Zimbabwe; predictors: electricity and internet use; estimator: ridge shrinkage 10. Leave one country out error 0.086 on the log scale (lower is better).
4. Variant C041: sample without Zimbabwe; predictors: electricity alone; estimator: ridge shrinkage 1. Leave one country out error 0.086 on the log scale (lower is better).
5. Variant G01: equal weights, weights population 0.25, active share 0.25, unmet need 0.25, fixed tests 0.25. Stability score 0.877 (higher is better), made of average rank correlation 0.753 and top 10 overlap 1.00.

## The combined model

One combined specification, run once, taking the winning settings from each family.

Funnel part: Variant F110: income adjustment 0.7, Gini 0.35, burden threshold 10 percent, monthly threshold 5 percent, household size multiplier 1.0, payment filter account, seller access 0.65, installation confidence 0.75. Tightness score 1.851 (lower is tighter). Applied to the five countries it gives final pools of: Nigeria 2,058,054, Kenya 411,319, Ghana 211,147, Rwanda 13,979, Zimbabwe 89,811 households. Its tightness score is 1.851. For scale, the actual subscriber counts are listed in the data section above, so every pool sits above its country count, as the falsification rule requires.

Comparison part: Variant C057: sample without Zimbabwe; predictors: electricity and internet use; estimator: ridge shrinkage 10. Leave one country out error 0.086 on the log scale (lower is better). Its leave one country out error is 0.086.

Guinea ranking part: Variant G01: equal weights, weights population 0.25, active share 0.25, unmet need 0.25, fixed tests 0.25. Stability score 0.877 (higher is better), made of average rank correlation 0.753 and top 10 overlap 1.00. Its top 10 prefectures, in order, are: Conakry, Siguiri, Faranah, Coyah, Kankan, Dubreka, Nzerekore, Gaoual, Labe, Boke.

## Limits

Two funnel variants can tie exactly when the monthly only income line sits above the combined burden line in every country, so the burden threshold stops binding. The two best funnel variants tie at 1.851 for exactly this reason: at a monthly threshold of 5 percent, changing the burden threshold from 10 to 15 percent changes no pool.

The funnel is an upper bound device: it says how many households could pass every filter, not how many will subscribe. The comparison family rests on five countries, one of which (Zimbabwe) is a category count rather than a pure Starlink count, and one of which (Rwanda) carries estimated prices. The Guinea ranking measures where measured demand and unmet need sit in the latest Ookla surface; six prefectures record no tests at all, so their place in any ranking rests on population and unmet need alone.

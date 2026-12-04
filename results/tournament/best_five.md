# The best five models, in plain words

Written 4 December 2026. The full table of all 200 variants is in results/tournament/tournament_results.csv and the method is in results/tournament/TOURNAMENT_LOG.md.

## What was tested

Three kinds of model were tested. The funnel asks how many households in a country could clear every practical hurdle to subscribing: having electricity, being able to pay for the kit spread over a year plus the monthly fee, being able to pay the monthly fee on its own, having a bank account or mobile money, being able to reach a seller, capacity being available, and being confident enough to install the kit. The comparison model asks which country facts best predict how many subscribers per million people a country actually has. The Guinea ranking asks which prefectures in Guinea look strongest when population, measured internet activity, unmet need and fixed line test activity are combined.

Of the 120 funnel variants, 15 were thrown out because they predicted fewer possible households than the subscribers who already exist in at least one country. A model that says reality is impossible is wrong, whatever else it gets right. Those failed variants are kept in the results table, not hidden.

## The best five

1. Variant F110: income adjustment 0.7, Gini 0.35, burden threshold 10 percent, monthly threshold 5 percent, household size multiplier 1.0, payment filter account, seller access 0.65, installation confidence 0.75. Tightness score 1.851 (lower is tighter).
2. Variant F112: income adjustment 0.7, Gini 0.35, burden threshold 15 percent, monthly threshold 5 percent, household size multiplier 1.0, payment filter account, seller access 0.65, installation confidence 0.75. Tightness score 1.851 (lower is tighter).
3. Variant C057: sample without Zimbabwe; predictors: electricity and internet use; estimator: ridge shrinkage 10. Leave one country out error 0.086 on the log scale (lower is better).
4. Variant C041: sample without Zimbabwe; predictors: electricity alone; estimator: ridge shrinkage 1. Leave one country out error 0.086 on the log scale (lower is better).
5. Variant G01: equal weights, weights population 0.25, active share 0.25, unmet need 0.25, fixed tests 0.25. Stability score 0.877 (higher is better), made of average rank correlation 0.753 and top 10 overlap 1.00.

## The combined model

The combined model takes the best settings from each family and runs them together once. Its funnel part gives these possible household pools: Nigeria 2,058,054, Kenya 411,319, Ghana 211,147, Rwanda 13,979, Zimbabwe 89,811. Every pool is above the real subscriber count for its country, which is the minimum test a funnel must pass. Its comparison part has a leave one country out error of 0.086 on the log scale, which means its typical prediction for a country it has not seen is off by a factor of about 1.34. Its Guinea ranking part puts these prefectures in the top 10, in order: Conakry, Siguiri, Faranah, Coyah, Kankan, Dubreka, Nzerekore, Gaoual, Labe, Boke.

## What to trust and what not to trust

Trust the direction: the funnel bounds are wide, so only tight variants that still clear reality in all five countries deserve attention. Do not trust any single number as a forecast. The comparison results rest on five countries only, the Zimbabwe count covers a wider satellite category than Starlink alone, and the Rwanda prices are estimates built from the other countries because no Rwanda price was on file. Guinea and Guinea-Bissau are separate countries; inside this tournament, nothing from Guinea-Bissau is used as a Guinea number. One labelled exception exists elsewhere in the study: the main funnel model uses Guinea-Bissau launch prices as the scenario anchor for Guinea, and says so wherever that scenario appears.

# ECO346 Assignment 3 (FA24-BED-083)

Language: Python. Run from the repo root: `python code/a3.py`.

## Q1. Joining data to a world map
1. Countries remaining in 2023: **210**
2. Units receiving a value (of 177): ISO_A3 **167**, ISO_A3_EH **169**, ADM0_A3 **167**
3. Best key: **ISO_A3_EH**. Units with no value, excluding Antarctica (7): French Southern and Antarctic Lands, Kosovo, Lesotho, Northern Cyprus, Somaliland, Ukraine, Western Sahara. Data rows with no map unit: **41**.

   ISO_A3 codes France and Norway as -99, so their data cannot match. Most unmatched rows are small islands or city states because the 1:110 million map is too coarse to draw them as separate units.

4. Focus country (k = 83): **Hong Kong SAR, China**. 2023 solar share: **0.53%**. Map unit after the join: **no**. This is because the 1:110 million world map is too coarse to include Hong Kong as a separate unit.
5. ![Solar share 2023](figures/q1_solar_2023.svg)

## Q2. Projections
| Continent | Web Mercator (%) | Equal Earth (%) |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

![Two projections](figures/q2_projections.svg)

A choropleth should use an equal-area projection such as Equal Earth, because readers judge how widespread a colour is by the area it covers. Web Mercator gives Europe 31.1% of land area and Africa only 10.2%. Equal Earth shows Africa at 22.2% and Europe at 17.1%. Mercator therefore makes European values look far more important and shrinks African ones, although the data are identical.

## Q3. Mapping change, 2013 to 2023
1. Map units with a change: **169**. Falls: **1** (Slovakia, about -0.004 points). Largest increase: **Palestine, 40.0 points**. Focus country (Hong Kong): **+0.53 points** (0.00% to 0.53%)
2. ![Change](figures/q3_change.svg)
3. I use a sequential palette: of 169 countries only one fell, by about 0.004 points, so the data effectively run one way from zero. A diverging palette would spend half its colours on almost nonexistent declines, leaving fewer shades to separate the increases, and would suggest a meaningful split between gainers and losers.

## Bonus
![Dorling cartogram](figures/bonus_dorling.svg)

The cartogram shows how many people live under each solar share. China, India and other populous countries dominate, while vast, sparsely populated places such as Russia, Canada and Greenland lose their visual weight. Small but crowded countries also become easier to see. Units without 2023 population data are omitted.

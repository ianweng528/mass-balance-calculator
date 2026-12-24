# Mass Balance Calculator

A Python tool that solves steady-state material balance problems for simple process units: mixers, separators, evaporators and blending.

## What is a mass balance?

Mass can't be created or destroyed, so for any process unit, what goes in must equal what comes out, plus whatever builds up inside. At steady state nothing builds up, so total mass in = total mass out. With no chemical reactions, the same rule holds for each component on its own (for example, the kilograms of ethanol going in equal the kilograms of ethanol coming out). One total balance plus one component balance gives a system of linear equations, which this tool solves with `numpy.linalg.solve` for the separator and blending problems.

## Features

| Option | Unit | You give | It finds |
|---|---|---|---|
| 1 | Mixer | two streams' flows and compositions | the mixed flow and composition |
| 2 | Separator / distillation column | feed flow and composition, both product compositions | both product flows |
| 3 | Evaporator / dryer | feed flow and composition, target product composition | product flow and solvent removed |
| 4 | Blending | target amount and composition, two stock compositions | how much of each stock |
| 5 | Mixer feeding a separator | two streams, then the separator product compositions | every stream in the two-unit process |

- Every result prints a table of all streams and checks that total mass and component mass balance.
- Optional stacked bar chart of the streams (saved as `mass_balance_chart.png`).
- Input checks: flows must be positive, fractions must be between 0 and 1, and a target or feed composition must lie between the two compositions it is made from or split into.

Units: mass flow in kg/h (kg for blending), compositions as mass fractions of component 1 (0 to 1).

## How to run

```bash
pip install -r requirements.txt
python mass_balance.py
```

The program asks `Run calculator (1) or tests (2)?`. Type `1` for the menu or `2` for the tests.

## Example output

Distillation column (option 2): 100 kg/h feed at 40% benzene, top product 95%, bottom product 5%.

```
Stream                        kg/h    Fraction 1    Fraction 2
Feed                        100.00         0.400         0.600
Top                          38.89         0.950         0.050
Bottom                       61.11         0.050         0.950
Total mass: 100.00 in, 100.00 out
Component 1: 40.00 in, 40.00 out
Mass balance satisfied.
```

Bar chart for option 5 (100 kg/h at 20% + 200 kg/h at 50%, fed to a separator with 95% top and 5% bottom):

![Mixer feeding a separator](example_chart.png)

## Tests

Choosing `2` runs 8 tests that print PASS or FAIL: four textbook cases, plus four bad inputs that must be rejected.

| Problem | Given | Answer |
|---|---|---|
| Mixer | 100 kg/h at 20% ethanol + 200 kg/h at 50% ethanol | 300 kg/h at 40% ethanol |
| Evaporator | 1,000 kg/h of 10% salt solution, concentrate to 25% | 400 kg/h product, 600 kg/h water removed |
| Blending | Make 500 kg at 40% from 30% and 70% stock | 375 kg of 30% + 125 kg of 70% |
| Distillation column | 100 kg/h feed at 40% benzene; top 95%, bottom 5% | Top 38.9 kg/h, bottom 61.1 kg/h |

Bad inputs tested: a negative flow, a fraction above 1, an evaporator target above 1, and a blend target outside the two stocks.

Result: 8 of 8 tests pass.

## Credits

I wrote this version of the calculator myself, using an AI tool (Claude) as a tutor for hints and code review. The first two commits in this repository (the mixer, evaporator, separator and blending functions) were written with Claude's help. Claude also drafted this README.

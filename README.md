# dicestats-cli

Roll dice from the terminal with a reproducible seed and see each total as an
ASCII histogram. Dice notation is `NdS`, so `3d6` rolls three six-sided dice
and `2d20` rolls two twenty-sided ones.

```
PYTHONPATH=src python -m dicestats 3d6 --rolls 1000 --seed 7
```

Useful flags: `--rolls` sets the sample size, `--seed` makes a run repeatable,
`--width` caps the bar length, and `--json` prints counts plus min, max, mean
and median instead of the chart.

Run the tests with `python -m unittest discover -s tests`.

# dicestats-cli

Simulate dice rolls with a fixed seed and print the totals as an ASCII
histogram. Dice notation is `NdS`, so `3d6` means three six-sided dice.

```
PYTHONPATH=src python -m dicestats 3d6 --rolls 1000 --seed 7
```

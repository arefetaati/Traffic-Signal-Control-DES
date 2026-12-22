# Stage 16 · One-hour controller comparison

Run these commands from the repository root with Python 3.12 or later.

```bash
python -m unittest discover -s tests
python -m stage16.run
```

The second command writes **rerun.csv** here. It replaces only that generated file.
[summary.csv](summary.csv) is the archived run. [Study notes and findings](../docs/16_results.md) explain the design and results.

Read the **Webster** and **QR** rows first. **Check** is a separate sensitivity test.
A positive delta means more waiting than Webster. Risk is the fraction of runs with positive delta.
All earlier code, documentation and pilot results are unchanged.

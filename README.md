# A correct amount can cite the wrong expense

Packing cost €37 in both years. An answer about 2025 can quote €37 from 2024 and pass a numeric check. What should an evidence check catch?

| Fictional expense | 2024 | 2025 |
|---|---:|---:|
| Packing | A · €37 | B · €37 |
| Postage | C · €68 | D · €51 |
| Storage | E · €51 | F · €23 |

## Try the six constructed answers

```sh
python3 evidence.py
python3 -m unittest -v
```

Python 3.9+, standard library only. [Six example answers](examples.json) get **6/6 amounts** and **2/6 fully supported answers**. The examples are deliberately written to exercise the checker. They contain no model responses, customer data or issuer filings.

| Question | What the checker finds |
|---|---|
| q1 and q6 | Correct amount, currency and cell |
| q2 | Right amount from the wrong year |
| q3 | Correct cell plus an irrelevant second cell |
| q4 | Same amount from a different expense |
| q5 | Right cell and number, wrong currency |

Copy the examples into `answers.json` and change q2's source to B. Run `python3 evidence.py answers.json`. The amount score stays at six and fully supported answers rise to three.

## Scope

For each question in [ledger.json](ledger.json), return an integer amount, ISO currency code and a list of source IDs. Each item and year resolves to exactly one cell. The program checks that cell independently of the claimed amount. Unknown IDs, additional sources and omitted citations have distinct labels.

Use this as a small software test for direct lookups. Aggregates, alternative evidence paths, unit conversion and real model performance are outside its scope.

Zhao Liu · Independent synthetic example. AI assistance supported coding and documentation.

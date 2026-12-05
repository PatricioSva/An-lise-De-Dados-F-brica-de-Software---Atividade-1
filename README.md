# Synthetic Enrollment Demand Lab

A personal learning project connecting academic database modeling, data engineering and forecasting. Every student, course, teacher and enrollment is generated locally: **no real data is used**. The original brModelo diagrams and Word document remain unchanged at the repository root. The SQLite schema is a simplified interpretation, not a literal conversion.

## Run

Python 3.10+:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python pipeline.py
python -m unittest discover -s tests -v
```

The command prints metrics and writes `output/features.csv` and `output/metrics.json`. Use `--seed 42` and `--output PATH` to control generation and output.

## Design and evaluation

`schema.sql` defines courses, teachers, students, sections and enrollments with keys and constraints. The pipeline creates an in-memory SQLite database, generates 24 synthetic terms for three courses, aggregates enrollments using SQL and constructs one- and two-term lags with Pandas. A last-term naive forecast is compared with ordinary least squares linear regression using lagged demand and known term parity. Terms 2–17 train the regression; terms 18–23 test it. Predictions are clipped at zero. MAE and RMSE are measured on the same 18 held-out rows. Each rolling prediction uses observed past demand, so this is not a six-term forecast made all at once.

The generator includes a known alternating pattern, trend and noise. Results demonstrate the workflow and do not establish real-world forecasting accuracy. There is no hyperparameter tuning, deployment, real student information or institutional affiliation. A real application would require authorized data, a defined forecast horizon, leakage controls, rolling evaluation and monitoring.

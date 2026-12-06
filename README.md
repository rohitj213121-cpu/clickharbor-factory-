# ClickHarbor-Factory — Automated Coding Task Factory (Track 1)

Automated Coding Task Factory built on **pallets/click** (`cdab890e57a30a9f437b88ce9652f7bfce980c1f`) following **Harbor v0.25.x** standardized architecture for the **Innodata AI Hackathon 2026**.

## Project Structure
- `factory/pipeline.py`: Automated task synthesizer generating 5 distinct Harbor 0.25.x task packages.
- `factory/validate_harbor.py`: Automated Harbor validation matrix runner (`nop` vs `oracle`).
- `generated_tasks/`: 5 complete, self-contained Harbor 0.25.x task packages.
- `validation_evidence/`: Execution logs and grading matrix verification report.
- `TECHNICAL_EXPLANATION.md`: Architectural decisions, commit rationale, and task variation strategy.

## Quick Start
```bash
pip install -r requirements.txt
python3 factory/pipeline.py
python3 factory/validate_harbor.py
```

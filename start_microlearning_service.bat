@echo off
echo Starting Gamified Micro-Learning Service...
cd gamified_micro_learning
python -m uvicorn app.main:app --host 0.0.0.0 --port 8006 --reload

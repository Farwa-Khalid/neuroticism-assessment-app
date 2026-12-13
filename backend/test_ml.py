"""Checks for the model reading bands and the gate. Run: python test_ml.py"""
import sys
sys.path.insert(0, ".")
from app.ml_model import build_reading

passed = failed = 0
def check(name, ok):
    global passed, failed
    if ok: passed += 1
    else: failed += 1; print("FAIL:", name)

def pred(p): return {"neurotic_probability": p, "words": 120}

check("no prediction gives nothing", build_reading(None, 2) is None)
check("no evidence hides the reading", build_reading(pred(0.9), 0) is None)
check("0.49 is no clear signal", build_reading(pred(0.49), 1)["band"] == "none")
check("0.62 'I'm fine' level is no clear signal", build_reading(pred(0.62), 1)["band"] == "none")
check("0.65 is a slight resemblance", build_reading(pred(0.65), 1)["band"] == "slight")
check("0.80 is a slight resemblance", build_reading(pred(0.80), 3)["band"] == "slight")
check("0.31 is away", build_reading(pred(0.31), 1)["band"] == "away")
check("0.35 is away", build_reading(pred(0.35), 1)["band"] == "away")
check("0.36 is no clear signal", build_reading(pred(0.36), 1)["band"] == "none")
print(f"{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)

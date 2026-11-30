import json
from pathlib import Path
from mrn_check.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_code_ok(capsys):
    assert main(["code", "99IT9876AB88901209"]) == 0
    assert "ok" in capsys.readouterr().out


def test_code_bad():
    assert main(["code", "99IT9876AB88901200"]) == 1


def test_make(capsys):
    assert main(["make", "99IT9876AB8890120"]) == 0
    assert capsys.readouterr().out.strip() == "99IT9876AB88901209"


def test_csv_clean():
    assert main(["csv", str(EX / "mrn-clean.csv")]) == 0


def test_csv_messy(capsys):
    assert main(["csv", str(EX / "mrn.csv"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    reasons = {r["reason"] for r in data["results"] if not r["ok"]}
    assert "bad-check" in reasons
    assert "unknown-country" in reasons


def test_missing():
    assert main(["csv", "/no/mrn.csv"]) == 2

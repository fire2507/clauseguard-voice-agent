from pathlib import Path
from backend.app.services.parser import split_into_clauses


def test_split_sample_contract_into_four_clauses():
    sample_path = Path(__file__).resolve().parent.parent / "sample_contracts" / "startup_offer_trap.txt"
    text = sample_path.read_text(encoding="utf-8")
    clauses = split_into_clauses(text)
    assert len(clauses) == 4
    assert "clause_2" in clauses
    assert "INTELLECTUAL PROPERTY" in clauses["clause_2"]

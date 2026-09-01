from src.service import greeting

def test_greeting():
    assert greeting("Dev") == "Hello, Dev"

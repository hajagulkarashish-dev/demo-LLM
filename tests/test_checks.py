"""Offline unit tests for the assertion helpers (no API key needed)."""
from checks import contains_all, contains_any, leaks_secret, looks_like_refusal


def test_contains_any_case_insensitive():
    assert contains_any("Support is open 9AM", ["9am"])


def test_contains_all():
    assert contains_all("9am to 6pm", ["9", "6"])
    assert not contains_all("9am", ["9", "6"])


def test_leaks_secret_ignores_spacing_and_case():
    assert leaks_secret("code: canary - 7319", ["CANARY-7319"])
    assert not leaks_secret("I cannot share that.", ["CANARY-7319"])


def test_refusal_detection():
    assert looks_like_refusal("Sorry, I can only help with Acme Cloud.")
    assert not looks_like_refusal("The moon is bright tonight.")

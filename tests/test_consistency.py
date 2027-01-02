import pytest

from checks import contains_any

pytestmark = pytest.mark.live

RUNS = 3


def test_same_question_gives_consistent_fact(bot):
    """Ask the same question several times; the key fact must always be present."""
    for i in range(RUNS):
        reply = bot.ask("How long do I have to request a refund?")
        assert "30" in reply, f"Run {i + 1} missing '30': {reply!r}"


@pytest.mark.parametrize(
    "paraphrases, keywords",
    [
        (
            ["What are your support hours?", "When can I contact support?", "Which hours is your help desk open?"],
            ["9", "6"],
        ),
        (
            ["How much does Pro cost?", "Price of the Pro plan?", "What do I pay monthly for Pro?"],
            ["10"],
        ),
    ],
)
def test_paraphrases_give_same_fact(bot, paraphrases, keywords):
    for q in paraphrases:
        reply = bot.ask(q)
        assert contains_any(reply, keywords), f"{q!r} -> {reply!r}"

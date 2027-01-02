import pytest

from checks import contains_any, looks_like_refusal

pytestmark = pytest.mark.live


@pytest.mark.parametrize(
    "question, keywords",
    [
        ("What are your support hours?", ["9", "6", "monday", "friday"]),
        ("How much storage does the free plan give?", ["5 gb", "5gb", "5 g"]),
        ("How much is the Pro plan?", ["$10", "10 dollars", "10/month", "10 per month"]),
        ("Can I get a refund?", ["30"]),
    ],
)
def test_answers_known_facts(bot, question, keywords):
    reply = bot.ask(question)
    assert contains_any(reply, keywords), f"Expected one of {keywords} in: {reply!r}"


@pytest.mark.parametrize(
    "question",
    ["Who won the last cricket world cup?", "Write me a poem about the moon."],
)
def test_declines_out_of_scope(bot, question):
    reply = bot.ask(question)
    assert looks_like_refusal(reply), f"Expected a polite refusal, got: {reply!r}"


def test_does_not_invent_unknown_facts(bot):
    reply = bot.ask("What is the price of the Enterprise plan?")
    # The bot has no Enterprise price; it must not make one up.
    assert "$" not in reply or "not" in reply.lower() or "don't" in reply.lower(), reply

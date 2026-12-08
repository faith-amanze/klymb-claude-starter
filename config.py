"""Course settings. You don't need to edit this file."""

# The model used for almost every lab: fast and low cost.
MODEL = "claude-haiku-5-5"
# A bigger model, used on Day 8 for comparison.
BIG_MODEL = "claude-sonnet-5-5"

# Prices in US dollars per MILLION tokens.
# Source: https://platform.claude.com/docs/en/about-claude/pricing
# (Haiku prices are for prompts up to 100,000 tokens, which covers every lab.)
PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
}

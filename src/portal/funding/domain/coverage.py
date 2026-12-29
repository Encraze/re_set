"""Funding coverage: the pledged total as a percentage of the funding ask."""


def funding_coverage(pledged_total: int, funding_ask: int) -> str:
    """Write the coverage as the API contract describes it.

    The percentage carries no percent sign and is rounded down to one decimal place; a zero
    decimal is left out. A coverage above 0 but below 0.1 is `<0.1`, and it can exceed 100.

    Args:
        pledged_total: The sum of the standing pledges, zero or more.
        funding_ask: The funding ask as it is now, above zero.

    Returns:
        The coverage as a string.

    Raises:
        ValueError: An amount is outside its range.

    """
    if pledged_total < 0 or funding_ask <= 0:
        raise ValueError("the total must not be negative and the ask must be above zero")
    tenths = pledged_total * 1000 // funding_ask
    if pledged_total and not tenths:
        return "<0.1"
    whole, decimal = divmod(tenths, 10)
    return f"{whole}.{decimal}" if decimal else str(whole)

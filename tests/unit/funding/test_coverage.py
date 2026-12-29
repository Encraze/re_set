"""Funding coverage: the pledged total as a percentage of the funding ask."""

import ast
from pathlib import Path
from types import ModuleType

import pytest

from portal.funding.domain import conditions, coverage, readers
from portal.funding.domain.coverage import funding_coverage


@pytest.mark.parametrize(
    ("pledged_total", "funding_ask", "expected"),
    [
        (0, 50_000, "0"),
        (1, 50_000, "<0.1"),
        (999, 1_000_000, "<0.1"),
        (1, 1_000, "0.1"),
        (13_399, 100_000, "13.3"),
        (2, 15, "13.3"),
        (10_000, 50_000, "20"),
        (10_000, 40_000, "25"),
        (49_999, 50_000, "99.9"),
        (50_000, 50_000, "100"),
        (60_000, 40_000, "150"),
        (50_001, 40_000, "125"),
        (10**30 - 1, 10**30, "99.9"),
    ],
)
def test_coverage_is_rounded_down_to_one_decimal(
    pledged_total: int, funding_ask: int, expected: str
) -> None:
    assert funding_coverage(pledged_total, funding_ask) == expected


@pytest.mark.parametrize(("pledged_total", "funding_ask"), [(1, 0), (1, -1), (-1, 100)])
def test_coverage_refuses_amounts_outside_its_range(pledged_total: int, funding_ask: int) -> None:
    with pytest.raises(ValueError, match="must not be negative"):
        funding_coverage(pledged_total, funding_ask)


@pytest.mark.parametrize("module", [conditions, coverage, readers])
def test_no_floating_point_number_is_used(module: ModuleType) -> None:
    source = Path(str(module.__file__)).read_text(encoding="utf-8")

    for node in ast.walk(ast.parse(source)):
        assert not isinstance(node, ast.Div)
        assert not (isinstance(node, ast.Constant) and isinstance(node.value, float))
        assert not (isinstance(node, ast.Name) and node.id == "float")

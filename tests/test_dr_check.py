import copy
import json
from datetime import date
from pathlib import Path

import pytest

from dr_check import InventoryError, check, recovery_order
from dr_check.__main__ import main

TODAY = date(2026, 12, 1)
BASE = {
    "tiers": {
        "fast": {"rto_minutes": 60, "rpo_minutes": 15, "test_every_days": 180},
        "slow": {"rto_minutes": 480, "rpo_minutes": 240, "test_every_days": 365},
    },
    "services": {
        "app": {
            "tier": "fast",
            "owner": "team",
            "depends_on": ["db"],
            "last_test": {"date": "2026-11-01", "rto_minutes": 60, "rpo_minutes": 15},
        },
        "db": {
            "tier": "fast",
            "owner": "team",
            "last_test": {"date": "2026-11-01", "rto_minutes": 30, "rpo_minutes": 5},
        },
    },
}


@pytest.fixture
def inventory():
    return copy.deepcopy(BASE)


def messages(inventory):
    return [finding.message for finding in check(inventory, TODAY)]


def test_meeting_targets_exactly_is_clean(inventory):
    assert messages(inventory) == []


def test_dependencies_recover_first(inventory):
    assert recovery_order(inventory) == ["db", "app"]


@pytest.mark.parametrize("metric", ["rto", "rpo"])
def test_missed_target(inventory, metric):
    inventory["services"]["app"]["last_test"][f"{metric}_minutes"] = 61
    assert messages(inventory)[0].startswith(f"{metric.upper()} missed")


def test_stale_and_missing_tests(inventory):
    inventory["services"]["app"]["last_test"]["date"] = "2026-01-01"
    del inventory["services"]["db"]["last_test"]
    assert messages(inventory) == ["never tested", "last test was 334 days ago, limit is 180"]


def test_missing_owner(inventory):
    inventory["services"]["db"]["owner"] = ""
    assert messages(inventory) == ["no owner"]


def test_slower_dependency_is_reported(inventory):
    inventory["services"]["db"]["tier"] = "slow"
    assert "slower RTO target" in messages(inventory)[0]


@pytest.mark.parametrize(
    "service,field,value",
    [
        ("db", "depends_on", ["app"]),
        ("db", "depends_on", ["missing"]),
        ("db", "tier", "missing"),
        ("db", "last_test", {"date": "2027-01-01", "rto_minutes": 1, "rpo_minutes": 1}),
    ],
)
def test_invalid_inventory(inventory, service, field, value):
    inventory["services"][service][field] = value
    with pytest.raises(InventoryError):
        check(inventory, TODAY)


def test_exit_codes(tmp_path):
    good = tmp_path / "good.json"
    good.write_text(json.dumps(BASE))
    broken = tmp_path / "broken.json"
    broken.write_text("{}")
    assert main([str(good), "--today", "2026-12-01"]) == 0
    assert main([str(Path("examples/inventory.json")), "--today", "2026-12-01"]) == 1
    assert main([str(broken)]) == 2

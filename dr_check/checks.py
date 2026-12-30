from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from graphlib import CycleError, TopologicalSorter


class InventoryError(ValueError):
    """The inventory cannot be evaluated."""


@dataclass(frozen=True)
class Finding:
    service: str
    message: str


def recovery_order(inventory: dict) -> list[str]:
    """Return services with every dependency ahead of what needs it."""
    services = inventory["services"]
    graph = {name: service.get("depends_on", []) for name, service in services.items()}
    for name, needs in graph.items():
        for dependency in needs:
            if dependency not in services:
                raise InventoryError(f"{name} depends on unknown service {dependency}")
    try:
        return list(TopologicalSorter(graph).static_order())
    except CycleError as error:
        raise InventoryError("circular dependency: " + " > ".join(error.args[1])) from error


def check(inventory: dict, today: date) -> list[Finding]:
    """Compare each service's last test with the targets for its tier."""
    findings: list[Finding] = []
    services, tiers = inventory["services"], inventory["tiers"]
    for name in recovery_order(inventory):
        service = services[name]
        if service["tier"] not in tiers:
            raise InventoryError(f"{name} uses unknown tier {service['tier']}")
        tier = tiers[service["tier"]]

        if not service.get("owner"):
            findings.append(Finding(name, "no owner"))

        for dependency in service.get("depends_on", []):
            needed = tiers.get(services[dependency]["tier"])
            if needed and needed["rto_minutes"] > tier["rto_minutes"]:
                findings.append(Finding(
                    name,
                    f"depends on {dependency}, which has a slower RTO target "
                    f"({needed['rto_minutes']} min against {tier['rto_minutes']} min)",
                ))

        test = service.get("last_test")
        if not test:
            findings.append(Finding(name, "never tested"))
            continue
        age = (today - date.fromisoformat(test["date"])).days
        if age < 0:
            raise InventoryError(f"{name} has a test date in the future")
        if age > tier["test_every_days"]:
            findings.append(Finding(
                name, f"last test was {age} days ago, limit is {tier['test_every_days']}"
            ))
        for metric in ("rto", "rpo"):
            actual, target = test[f"{metric}_minutes"], tier[f"{metric}_minutes"]
            if actual > target:
                findings.append(Finding(
                    name, f"{metric.upper()} missed: {actual} min, target {target} min"
                ))
    return findings

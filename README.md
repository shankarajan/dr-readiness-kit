# dr-readiness-kit

[![tests](https://github.com/shankarajan/dr-readiness-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/dr-readiness-kit/actions/workflows/tests.yml)

A disaster recovery plan is only as good as its last test. This kit has runbook templates and a checker that compares real test results with your recovery targets.

```mermaid
flowchart LR
    T[Set tiers<br/>RTO and RPO] --> R[Write runbooks]
    R --> X[Tabletop exercise]
    X --> F[Failover test]
    F --> C[Check results]
    C -- Gaps --> R
    C -- Targets met --> N[Schedule next test]
    N --> F
```

- **RTO:** how long a service may take to recover
- **RPO:** how much recent data the business can afford to lose

## Check your readiness

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/dr-readiness-kit.git
cd dr-readiness-kit
python -m dr_check examples/inventory.json --today 2026-12-01
```

```text
Recovery order: identity > database > customer-portal
Findings: 3
  customer-portal: depends on database, which has a slower RTO target (480 min against 60 min)
  customer-portal: last test was 275 days ago, limit is 180
  customer-portal: RTO missed: 75 min, target 60 min
```

The checker reports:

- services that missed their RTO or RPO in testing
- services never tested, or not tested recently enough
- services without an owner
- services that rely on something slower to recover than they are
- the order to recover services in, and any circular dependencies

It exits with `1` when there are findings, so it can run on a schedule in CI.

## Templates

| Template | Use it to |
|---|---|
| [Runbook](templates/runbook.md) | Recover one service, step by step |
| [Tabletop exercise](templates/tabletop-exercise.md) | Find gaps by talking through a scenario |
| [Failover test report](templates/failover-test-report.md) | Record what happened against the targets |

## Limits

The tiers in the example are illustrative. Set yours from a business impact analysis. The checker relies on the results you enter and does not connect to any replication or backup product.

## Questions and contributions

Issues and pull requests are welcome. Please leave out credentials, account IDs and anything confidential. If this helped you, a star helps others find it.

## License

[MIT](LICENSE)

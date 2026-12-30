# dr-readiness-kit

[![tests](https://github.com/shankarajan/dr-readiness-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/dr-readiness-kit/actions/workflows/tests.yml)

A disaster recovery plan is only as good as its last test. This kit has ready-to-use runbook templates, and a checker that compares real test results with the recovery targets your business agreed to.

**Jump to:** [Start](#start) · [Architecture](#architecture) · [Templates](#templates) · [What it checks](#what-it-checks) · [Inventory](#inventory-reference) · [Run it in CI](#run-it-every-week) · [Choosing a strategy](#choosing-a-strategy) · [Limits](#assumptions-and-limits) · [Vendor documentation](#vendor-documentation)

## Start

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

The first finding is the kind that plans often hide: the portal promises recovery in one hour, but the database it needs is allowed eight.

## Architecture

![Workflow from production systems, through replication and testing, to proof of recovery](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fdr-readiness-kit%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fdr-readiness-kit%2Fmain%2Fdocs%2Fworkflow.drawio)

The replication products move your data. This kit covers the part they leave to you: runbooks, tests and evidence.

![The recovery test cycle, as a flowchart](docs/workflow.svg)

- **RTO**, recovery time objective: how long a service may take to come back
- **RPO**, recovery point objective: how much recent data the business can afford to lose

## Templates

| Template | Use it to |
|---|---|
| [Runbook](templates/runbook.md) | Recover one service, step by step |
| [Tabletop exercise](templates/tabletop-exercise.md) | Find gaps by talking through a scenario |
| [Failover test report](templates/failover-test-report.md) | Record what happened against the targets |

Start with a tabletop exercise. It needs only a meeting, and it usually finds missing access, contacts and dependencies.

## What it checks

| Finding | Meaning | What to do |
|---|---|---|
| `RTO missed` or `RPO missed` | The last test was slower, or lost more data, than allowed | Improve recovery, or agree a new target with the business |
| `never tested` | No evidence at all | Schedule a test |
| `last test was N days ago` | The evidence is too old for this tier | Test again |
| `depends on X, which has a slower RTO target` | The target cannot be met as planned | Raise the tier of the dependency |
| `no owner` | Nobody is responsible | Assign one |

It also prints the order to recover services in, and stops if two services depend on each other in a circle.

| Exit code | Meaning |
|---|---|
| 0 | No findings |
| 1 | At least one finding |
| 2 | The inventory could not be used |

## Inventory reference

Copy [`examples/inventory.json`](examples/inventory.json) and edit it.

| Field | Meaning |
|---|---|
| `tiers.<name>.rto_minutes` | Longest allowed recovery time |
| `tiers.<name>.rpo_minutes` | Most data loss allowed, as time |
| `tiers.<name>.test_every_days` | Oldest acceptable test |
| `services.<name>.tier` | Which targets apply |
| `services.<name>.owner` | Who is responsible |
| `services.<name>.depends_on` | Optional list of services that must come back first |
| `services.<name>.last_test` | Date and measured `rto_minutes` and `rpo_minutes`. Leave it out if never tested |

### How to measure a test

- **Actual RTO:** from the decision to fail over until the service owner confirms it works. Not until the servers start.
- **Actual RPO:** the time between the last transaction present after recovery and the moment of failure.

## Run it every week

Keep your inventory in a private repository and add this workflow. It fails when evidence goes stale, even if nobody changed anything.

```yaml
name: dr-readiness
on:
  schedule:
    - cron: "0 7 * * 1"
  workflow_dispatch:
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/checkout@v4
        with:
          repository: shankarajan/dr-readiness-kit
          path: kit
      - run: PYTHONPATH=kit python3 -m dr_check inventory.json
```

For production, pin the second checkout to a commit with `ref`.

## Choosing a strategy

AWS describes four common strategies, and the idea applies to any platform. Recovery gets faster from top to bottom, and so does cost:

| Strategy | What runs in the recovery location | Suits |
|---|---|---|
| Backup and restore | Only backups | Services that can wait hours |
| Pilot light | Live data, with servers switched off | Important services with some tolerance |
| Warm standby | A small working copy | Services that must return in minutes |
| Active-active | Full capacity in both places | The few services that cannot stop |

Replication protects against losing a site. It does not protect against deletion or ransomware, because it copies the damage. Keep separate backups that production administrators cannot delete.

## Assumptions and limits

- The tiers in the example are illustrative. Set yours from a business impact analysis.
- The checker trusts the results you enter and does not connect to any product.
- It compares targets service by service. It does not add up the time of a whole recovery chain, so a sequence of services can take longer than each one alone.

## Troubleshooting

| Problem | Try |
|---|---|
| `error: missing field` | Compare your file with the example |
| `circular dependency` | Decide which service can start without the other, and remove that link |
| `test date in the future` | Dates use year-month-day |
| `No module named dr_check` | Run it from the repository folder, or set `PYTHONPATH` |

## File tree

```text
dr-readiness-kit/
├── .github/workflows/tests.yml  runs the tests on every change
├── docs/               diagrams, as images and editable draw.io files
├── dr_check/
│   ├── checks.py                the rules and recovery order
│   └── __main__.py              the command line
├── examples/inventory.json      fictional services to try
├── templates/                   runbook, exercise and report
├── tests/test_dr_check.py
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## Vendor documentation

| Product | Source |
|---|---|
| VMware Live Site Recovery | [Overview](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/overview/overview-of-vmware-site-recovery-manager.html) and [testing a recovery plan](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html) |
| Azure Site Recovery | [Recovery plans](https://learn.microsoft.com/en-us/azure/site-recovery/recovery-plan-overview), [failover](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-failover) and [Active Directory and DNS](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-active-directory) |
| AWS | [Disaster recovery options](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) and [recovery strategies](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_disaster_recovery.html) |
| Any platform | [NIST SP 800-34, contingency planning](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) |

## Questions and contributions

Issues and pull requests are welcome. Please leave out real service names, credentials and anything confidential. If this helped you, a star helps others find it.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by any vendor named here. Diagrams were made with draw.io. Product names and icons belong to their owners.

# Recovery runbook: <service>

| Field | Value |
|---|---|
| Service owner | |
| Tier, RTO, RPO | |
| Primary and recovery locations | |
| Depends on | |
| Last tested | |

## When to use this

State the trigger, who may declare a disaster, and how to reach them if normal communication is down.

## Before failover

- [ ] Incident declared by an authorized person, with the time recorded
- [ ] Dependencies are recovered, starting with identity, DNS and networking
- [ ] Replication state checked and expected data loss recorded
- [ ] Primary is isolated, so both sites cannot accept writes
- [ ] If compromise is suspected, the recovery point is confirmed clean

## Failover

| Step | Action | Owner | Expected result | Time |
|---|---|---|---|---|
| 1 | | | | |

## Validation

- [ ] Users can sign in
- [ ] A test transaction completes and is stored
- [ ] Monitoring, logging and backups run in the recovery location
- [ ] The service owner confirms recovery, with the time recorded

## Failback

Describe reverse replication, the cutover window, and the point after which rolling back is no longer possible.

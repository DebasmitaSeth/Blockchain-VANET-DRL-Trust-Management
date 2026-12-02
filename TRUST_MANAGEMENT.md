# Dynamic Trust Management

## What was added

The `trust/` package implements four trust dimensions:

- **Direct trust:** Beta-smoothed ratio of independently corroborated consistent
  and inconsistent interactions.
- **Behavioural trust:** Mean of the vehicle's most recent independently
  corroborated report outcomes (up to 10 observations).
- **Contextual trust:** Checks whether the event category is recognised, whether
  the reported event location is plausible relative to the receiver, and whether
  recent independent reports support the same event.
- **Historical trust:** Exponential moving average of the current direct,
  behavioural and contextual evidence.

The initial weights are:

```text
Direct       0.30
Behavioural  0.25
Contextual   0.25
Historical   0.20
```

They sum to 1.0 and are starting experimental parameters, not proven optimal
weights. They should be tuned and tested in the project's sensitivity analysis.

## Important protection against label leakage

The trust calculation does **not** use `ground_truth`, `actual_event_type`,
`attack_label`, `attack_active`, or `Vehicle.is_malicious`. These fields are
reserved for attack generation and evaluation. The trust manager uses the
reported message and independently observed message history only.

For a first report without independent corroboration, direct trust remains
neutral (0.5) instead of assuming the report is either true or false.

## Sybil handling

Trust records are keyed by `physical_source_id` rather than the claimed
`sender_id`. Therefore, changing a claimed Sybil identity does not create a
fresh trust record in this prototype. This is a simulation-level identity
binding, not a cryptographic Sybil defence.

## Output

The simulation writes trust history to:

```text
outputs/trust_scores.csv
```

It includes timestamp, vehicle ID, all four trust components, final trust
score, and the direct-trust interaction counters.

## Run

```bash
python main.py
python test_trust.py
python test_attack.py
```

No additional third-party package is required for this trust module.

## Current scope / limitations

The repository currently contains the VANET environment and attack prototype.
It does not yet contain the DQN agent or blockchain ledger modules from the
master roadmap. The trust score is exposed on each `Vehicle` as
`trust_score` and `trust_components`, so it can be added to the DQN state and
written to a future blockchain reputation transaction when those modules are
implemented.

The current synthetic environment does not model verified real-world events.
Contextual corroboration is therefore only a prototype signal. Meaningful
false-information experiments require a shared event ground-truth model and
independent evidence generation, as already noted in `NOTES.txt`.

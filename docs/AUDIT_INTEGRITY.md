# Audit Integrity

Agent Sentinel already stores a hash chain for `AuditEvent` records.

## Current Fields

- `prev_hash`: hash of the previous event for the same task, or `GENESIS`.
- `event_hash`: SHA-256 hash of `prev_hash + canonical_json(event_envelope)`.
- `id`: event identifier; included in the event envelope.
- `task_id`: task identifier; included in the event envelope.
- `event_type`: event semantic type; included in the event envelope.
- `actor_type` and `actor_id`: actor identity fields; included in the event envelope.
- `payload_json`: sanitized event payload.
- `created_at`: event timestamp.

## Canonical JSON

`app.audit.logger.canonical_json` serializes payloads with sorted keys and compact separators:

```text
json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
```

This makes hash calculation deterministic.

## Verification

Replay calls `verify_hash_chain(events)`.

Verification fails if:

- an event points to the wrong `prev_hash`;
- an event payload is modified after hashing;
- an event type, task ID, actor type, actor ID, or event ID is modified after hashing;
- event order is inconsistent for the task.

When verification fails, Replay adds:

```text
Audit hash chain verification failed.
```

## Secret Masking And Hashes

Phase 10 sanitizes AuditEvent payloads before persistence and hash calculation.

This means:

- cleartext tokens are not stored in AuditEvent;
- hashes prove integrity of the sanitized audit event envelope;
- reports can be generated without recovering secrets.

## Current Limitations

- The hash chain is stored in the same database as the events.
- There is no external immutable log sink.
- There is no signed export format.
- Hash verification is task-local, not global across all events.

## Future Hardening

Future production work should add:

- append-only external audit storage;
- signed exports;
- global event sequence numbers;
- tenant and actor identity binding;
- export verification CLI;
- periodic checkpoint hashes.

Future design:

```text
prev_hash
event_hash = sha256(prev_hash + canonical_json(event_envelope))
checkpoint_hash = sha256(last_event_hash + export_metadata)
signature = sign(checkpoint_hash)
```

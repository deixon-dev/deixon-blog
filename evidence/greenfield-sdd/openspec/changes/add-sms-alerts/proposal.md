# Add SMS alerts

## Why

On-call engineers miss email at night. Add SMS for critical failures.

## Requirements

- REQ-1: Critical failures send one SMS in addition to the email.
- REQ-2: SMS delivery retried exactly 5 times, no backoff.

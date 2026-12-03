# Notifications (current behavior)

The system sends email alerts for failed jobs.

## Requirements

- REQ-1: Every failed job produces exactly one email alert.
- REQ-2: Delivery retried up to 3 times with backoff; then the alert is
  dropped and the drop is logged.

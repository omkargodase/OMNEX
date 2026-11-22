# OMNEX Architecture Baseline

This document records architecture constraints approved for OMNEX Milestone 1 and later implementation. It does not authorize implementation of future prediction or trading engines.

## Latency and parallel inference

- Preserve the two-second P95 latency target.
- Measure latency against a recorded workload and environment before reporting the target as met.
- Keep the future inference architecture capable of parallel execution for independent inference work. Milestone 1 does not implement inference engines.

## Event idempotency and prediction identity

- Event idempotency identifies/rejects duplicate event processing.
- Prediction identity identifies a prediction result.
- Keep these concepts and their identities separate. Do not use an event idempotency key as a prediction identity.
- The exact identity fields and persistence semantics must follow the approved detailed implementation plan; this document does not invent them.

## Underlying and option predictions

- Underlying predictions and option predictions have separate identities.
- Do not merge an underlying prediction and an option prediction into one identity.
- Milestone 1 does not calculate or generate either prediction.

## Candle colour and tradeability

- Candle-colour classification is separate from execution-cost tradeability.
- Tradeability assessment includes execution considerations such as spread, liquidity, slippage, costs, and data freshness; these do not redefine the candle-colour prediction.
- Milestone 1 does not implement either prediction or trading decision engine.

## Authentication, sessions, and ownership

- Use short-lived access sessions and revocable refresh sessions. Refresh values are opaque, rotated, and stored only as hashes.
- Keep credentials in HttpOnly cookies with Secure enabled outside development/test. Require double-submit CSRF validation on cookie-authenticated state changes.
- Rotate session identity after authentication and privilege elevation. Require recent MFA for sensitive account actions.
- Enforce roles/permissions and application ownership checks together with transaction-local PostgreSQL RLS user context.
- Keep audit records attributable to the user/actor and request trace. Do not expose secrets or raw refresh values in audit data.
- Use distinct session-signing and MFA-encryption secrets supplied through ignored environment files. Do not commit `.env` or usable credentials.

## Current-stage boundary

The current stage uses historical/mock data and must visibly label mock data `MOCK`. It does not connect live broker APIs, place real-money orders, or generate future predictions.

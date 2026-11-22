# OMNEX Product Specification

**Product:** OMNEX — *Smarter Signals. Better Decisions.*
**Status:** Consolidated alignment specification; future implementation scope is not approved by this document.

## Authority, scope, and known gaps

This specification preserves the product requirements in the supplied OMNEX master brief, the product context in this conversation, and repository architecture constraints. It does not replace the original approved Detailed Implementation Plan. That plan and the previously referenced full screen-by-screen UI/UX blueprint are not present in the repository or supplied attachments available for this review. The available repository baseline is `docs/architecture-baseline.md`; the exact plan-specific acceptance criteria, screen layouts, and sequencing therefore remain to be cross-checked when the source is provided. Items marked **TBD** are intentionally unresolved; this document does not invent thresholds, data vendors, model rules, or milestone assignments.

The root repository was reviewed at `a8e18ff` (GitHub `master`). Milestone 1 is a foundation, not the complete product. Current frontend implementation is a connection/status screen. Backend implementation consists of identity/security foundations and mock market-data APIs and persistence. No future trading, prediction, or learning engine is represented as implemented here.

## Product definition and operating boundaries

OMNEX is a premium AI-assisted options intelligence and swing-trading research platform for Indian markets, initially NIFTY 50, BANK NIFTY, and SENSEX, with selected stock options later. It supports research and manual decisions; it does not place real-money orders. Historical and simulated data must be visibly identified as `MOCK`/`DEMO`. No live broker integration is in the current development stage.

The platform must distinguish a prediction from a recommendation and a recommendation from execution eligibility. An LLM may explain or summarize supplied evidence; it must not create predictions, unsupported facts, or trade justifications.

## Functional requirements

### Prediction and event identity

For each completed five-minute candle, the future intelligence system produces two independent outputs: the next underlying-index candle colour and the selected option-premium candle colour. Each output supports `GREEN`, `RED`, and `NEUTRAL` with calibrated probabilities, model version, event/prediction timestamps, and source-data freshness. Underlying and option predictions have separate identities. Event idempotency prevents duplicate event processing; it is not a prediction identifier. Candle-colour prediction remains separate from price-movement prediction.

Execution tradeability is a separate assessment. It evaluates bid/ask spread, liquidity, expected slippage, fees/other execution costs, and data freshness. A directional prediction alone never makes a trade eligible. Exact probability calibration, data-freshness limits, slippage model, fees, market calendar, and prediction identity fields must follow the missing approved plan or be approved separately.

### Decisions, evidence, and risk

Trade Intelligence may issue `BUY CALL`, `BUY PUT`, `WAIT`, or `NO TRADE`; for an existing position it may issue `HOLD` or `EXIT`. A recommendation includes entry zone, stop-loss, target(s), risk/reward, risk-based position size, maximum potential loss, timestamp, model/data versions, supporting and contradicting evidence, and an explicit reason. Reject trades that violate approved capital/risk limits or execution-quality rules. Numeric limits and exact formulas are TBD; do not infer defaults.

Evidence must be attributable to its source and freshness and may include technical indicators, candle patterns/price action, options chain and Greeks/IV/OI, fundamentals, relevant news/events, sentiment, macro conditions, and risk/execution analysis. Explain why evidence supports or contradicts a recommendation. Missing, stale, or unavailable evidence must be stated, not silently replaced.

Signals, decisions, input snapshots, paper-trade actions, and outcomes must be recorded with audit identity so model performance can be evaluated and improvements controlled. Model validation, promotion, and rollback require explicit gates; those gates are TBD.

### Options and learning

Options research covers the supported underlyings, expiries, calls/puts, strike selection, Greeks, implied volatility, open interest and its change, time decay, bid/ask, liquidity, and execution costs. The current Milestone 1 option-chain contract does not yet expose Greeks, IV, or change in OI; those are future data-contract requirements, not current capabilities.

Learning capabilities include trade feedback, AI Learning Centre, strategy performance, model experiments/history, trade replay, `Why Not Trade` analysis, missed opportunities, and model validation/promotion/rollback. These are not currently implemented.

## Module catalogue and current implementation

| Module | Purpose and key interactions | Data and API dependency | Current frontend / backend status |
|---|---|---|---|
| Dashboard | Market overview; inspect instrument status, research summaries, predictions, active recommendations, alerts, and positions. Select market context and drill into evidence. | Instrument, market-data freshness, prediction/recommendation, risk, position, alert, and health contracts. Only health and mock market-data contracts exist. | Frontend: foundation status screen only. Backend: health and mock market data; no dashboard aggregation. |
| Trade Intelligence | Review BUY CALL/BUY PUT/WAIT/NO TRADE, or HOLD/EXIT, setup levels, size, risk/reward, eligibility, and supporting/contradicting evidence. | Independent underlying/option predictions, evidence, option tradeability, risk limits, recommendation and audit contracts. None of these decision APIs exist. | Not implemented in UI or backend. |
| Advanced Charts | Inspect five-minute candles, price/volume, approved indicators and patterns, and synchronized underlying/option context. Select interval/symbol and inspect a candle’s evidence. | Historical bars, indicator/pattern overlays, prediction annotations, timestamps and provenance. Mock five-minute bars exist; chart/indicator APIs do not. | Not implemented in UI; only mock bar API exists. |
| Option Chain | Choose underlying/expiry; compare CE/PE strikes, Greeks, IV, OI/change, prices, liquidity, freshness, and execution costs. | Current mock option-chain endpoint and snapshot persistence; future Greeks/IV/change-OI, expiry/calendar, liquidity and tradeability contracts. | No option-chain UI. Backend provides mock chain and persistence, but not all required fields or execution assessment. |
| Market Scanner | Filter/rank approved instruments and option opportunities; inspect why a result matched and its data freshness/tradeability. | Instrument universe, criteria, market/options data, risk/execution eligibility. No scanner APIs. Filter definitions are TBD. | Not implemented in UI or backend. |
| Strategy Lab | Define/review strategies and inspect historical evaluation and risk characteristics; compare versions. | Versioned strategy definitions, historical inputs, backtest metrics, model/strategy experiment records. No strategy APIs. | Not implemented in UI or backend. |
| Paper Trading | Manually simulate eligible decisions and manage simulated order/position lifecycle; inspect fills, costs, stop/target changes, and outcomes. | Recommendation, tradeability, simulated order/fill/position, market snapshots and audit trail. No paper-trading APIs. | Not implemented in UI or backend. No real orders are allowed. |
| Performance | Review strategy and paper-trade outcomes, costs, drawdown, risk and model performance with time/strategy filters. | Audited trade outcomes, snapshots, benchmark definitions, model versions. No performance APIs. | Not implemented in UI or backend. Metric definitions are TBD. |
| Learning Hub | Submit trade feedback; inspect experiments/history, replay, missed opportunities, `Why Not Trade`, validation, promotion and rollback. | Feedback, signals, decisions, data snapshots/outcomes, experiment tracking and validated model registry. MLflow is an approved architectural component; no integration exists. | Not implemented in UI or backend. |
| Alerts | Configure and review market, decision, risk, data-quality and system alerts; acknowledge/dismiss and inspect source. | Alert rules, events, delivery/read status, preferences. No alert APIs. | Not implemented in UI or backend. Channels and thresholds are TBD. |
| News & Events | Review relevant, timestamped news/events and their source/context alongside market analysis; distinguish event time from ingestion time. | News/event source, timestamps, affected instruments and evidence links. No news/event API or provider. | Not implemented in UI or backend. Sources and relevance policy are TBD. |
| Settings | Manage profile/security, MFA and sessions; configure approved market, risk, chart, and alert preferences. | Existing identity/session/MFA APIs; future preference and risk-profile contracts. No settings UI or preference APIs. | Backend identity foundation exists; Settings UI and preferences do not. |

## Architecture constraints

- **Application:** Next.js, React, TypeScript, Tailwind CSS frontend; Python/FastAPI API; PostgreSQL persistence; Docker Compose development environment; modular monolith initially.
- **ML:** Scikit-learn and XGBoost for suitable workloads and MLflow for model tracking are approved target technologies. Their use is future work; dependencies or engines are not present in Milestone 1.
- **Latency:** Preserve the two-second P95 target and parallel execution for independent inference tasks. Report the target as met only with measured workload/environment evidence.
- **Identity and security:** Short-lived access sessions; opaque, hashed, revocable and rotated refresh sessions; secure HttpOnly cookie configuration; rotate session identity after login and privilege changes; CSRF for state-changing cookie-authenticated requests; MFA for sensitive actions; role/permission checks; application ownership plus transaction-local PostgreSQL RLS context; attributable audit events. Preserve the exact approved token transport and session behavior.
- **Data and audit:** Keep event identity, underlying-prediction identity, option-prediction identity, and any future execution identity distinct. Preserve source, timestamps, freshness, model/version, trace, and audit attribution.
- **Human execution:** Research/recommendations support manual execution and paper trading only; no broker integration or real-money order placement.

## Milestone 1 traceability matrix

Statuses describe the GitHub-backed Milestone 1 implementation, not product completion. “Implemented” is limited to the stated foundation. Acceptance criteria below are retained for regression; test evidence must come from actual runs.

| ID / requirement | Module | Frontend status | Backend / infrastructure status | Planned milestone | Acceptance criteria |
|---|---|---|---|---|---|
| M1-01 Git repository initialization and history | Platform | N/A | Implemented; root history preserved, frontend files are in root tree; `apps/web` also has a separate local repository. | M1 | Fresh clone of root has source/history; no `.env` is tracked; `apps/web` is a tree, not a gitlink. |
| M1-02 Docker Compose development environment | Platform | Served by Compose | Implemented: PostgreSQL, one-shot migration, API, web services. | M1 | `docker compose config` succeeds; services start and health checks pass without duplicate service containers or volume reset. |
| M1-03 FastAPI app and health endpoints | API / Dashboard | Consumes health through same-origin proxy | Implemented: `/health` reports backend and actual database query status. | M1 | API health returns expected fields; database shows connected only after `SELECT 1` succeeds. |
| M1-04 Next.js application shell | Dashboard | Implemented foundation status screen only | N/A | M1 | Screen shows Welcome to OMNEX, Backend Connected, Database Connected, Market Data Not Configured; clearly labels MOCK. |
| M1-05 PostgreSQL configuration and reproducible Alembic migrations | Platform / Data | N/A | Implemented; role initialization, Alembic configuration and ordered migrations in root project. | M1 | Fresh disposable DB upgrades to head; rerunning at head makes no schema change; never reset a persistent DB. |
| M1-06 Environment-specific configuration | Platform / Security | N/A | Implemented with settings and ignored local `.env` plus `.env.example`. | M1 | Development/test settings load explicitly; secrets are absent from Git; production rejects unsafe/missing secrets. |
| M1-07 Structured request tracing | Shared API | Trace ID available to UI clients via response header | Implemented middleware and tests. | M1 | Every request, including errors, has a valid generated or propagated trace ID in response and structured log context. |
| M1-08 User registration and login | Identity / Settings | No registration/login UI | Implemented API endpoints and password hashing. | M1 | Valid registration/login works; invalid credentials fail without disclosing sensitive account details. |
| M1-09 MFA enrollment and verification foundation | Identity / Settings | No MFA UI | Implemented TOTP API foundation with encrypted secret storage and sensitive-action checks. | M1 | Enrollment/verification succeeds with valid code; invalid code fails; secrets are encrypted at rest. |
| M1-10 Secure sessions, management and revocation | Identity / Settings | No session-management UI | Implemented short-lived access, opaque hashed refresh, rotation, logout, list/revoke flows. | M1 | Refresh rotates; replay/revoked/expired sessions fail; cookies have required flags by environment. |
| M1-11 CSRF for cookie-authenticated mutations | Identity / Settings | No authenticated UI integration | Implemented double-submit CSRF checks on protected mutations. | M1 | Mutation without matching CSRF token fails; valid token succeeds. |
| M1-12 Basic role and permission enforcement | Identity / Settings | No role-aware screens | Implemented role/permission data and API enforcement. | M1 | Authorized role succeeds; missing permission is denied; checks are not bypassed by client input. |
| M1-13 PostgreSQL RLS and cross-user isolation | Identity / Data | N/A | Implemented transaction-local user context and policies on user-owned identity/audit records. | M1 | Unscoped/cross-user reads and writes are denied in PostgreSQL integration tests. |
| M1-14 Structured audit schema and audit identity | Identity / Platform | N/A | Implemented owner/actor, event/entity, payload digest and trace identity fields. | M1 | Sensitive events persist actor/owner and trace identity without raw secrets or refresh values. |
| M1-15 Mock instrument and candle provider | Market Data / Charts | No data-browser UI | Implemented mock provider for NIFTY, BANKNIFTY and SENSEX and five-minute bars. | M1 | Provider responses are deterministic/testable as specified, carry `MOCK` provenance and reject unknown instruments. |
| M1-16 Mock five-minute candle endpoint | Market Data / Charts | No chart UI | Implemented mock bars API. | M1 | Returned bars are completed five-minute intervals with valid OHLC, timestamps and `MOCK` metadata. |
| M1-17 Mock options-chain endpoint with visible label and valid expiry | Option Chain | No option-chain UI; foundation screen labels mock data | Implemented mock API and `MOCK` response metadata. | M1 | API labels every simulated snapshot `MOCK`; fixture expiry is valid and non-stale under the test clock; UI never presents it as live data. |
| M1-18 PostgreSQL instruments, bars and option-chain tables | Market Data / Data | N/A | Implemented SQLAlchemy models and migrations for instruments, bars, contracts and snapshots/rows. | M1 | Migration creates constraints/keys and model schema matches persisted records. |
| M1-19 Store and retrieve mock five-minute candles | Market Data / Charts | No persistence UI | Implemented API/repository persistence and retrieval. | M1 | Save a mock candle to disposable PostgreSQL and retrieve the same instrument/timeframe/bar identity and values. |
| M1-20 Store and query mock option-chain snapshots | Option Chain / Data | No persistence UI | Implemented API/repository persistence and retrieval. | M1 | Save a mock snapshot and retrieve its contracts/rows and provenance from disposable PostgreSQL. |
| M1-21 Unit and integration test foundation | Platform | Frontend checks in CI | Implemented pytest unit and PostgreSQL integration suites. | M1 | Unit suite runs; DB suite runs only against disposable PostgreSQL and covers auth, RLS, and market persistence. |
| M1-22 CI workflow | Platform | Type generation, TypeScript, ESLint, build | Implemented GitHub Actions for API/PostgreSQL and web checks; current run passed after type generation was added. | M1 | Push/PR workflow passes all API and web jobs on a clean runner; retain run ID/commit evidence. |
| M1-23 Infrastructure/setup documentation | Platform | N/A | Implemented root README plus architecture baseline and contributor guide. | M1 | Fresh developer can configure local environment, start services, run tests, and follow data/security safeguards. |

## Product requirements traceability matrix

All future requirements are **not implemented** unless a current M1 capability is explicitly noted. No future milestone sequence is present in the available approved material; `M2+ / TBD` means scope and ordering require approval, not an assigned commitment.

| Requirement | Product module | Frontend implementation status | Backend implementation status | Planned milestone | Acceptance criteria |
|---|---|---|---|---|---|
| Index market research for NIFTY 50, BANK NIFTY, SENSEX; selected stock options later | Shared / Option Chain | No market-selection UI | M1 mock instruments only; no stock-options universe | M2+ / TBD | Supported universe is explicit and every result identifies instrument/exchange/type; no unsupported symbol is silently treated as available. |
| Dashboard overview and drill-down | Dashboard | M1 connection/status shell only | Health and mock-data APIs only; no dashboard aggregation | M2+ / TBD | Every displayed metric has an API source/time/provenance and drill-down; loading, empty, stale, error and disconnected states are explicit. |
| BUY CALL, BUY PUT, WAIT, NO TRADE decision with entry, stop, target, R/R, size and max loss | Trade Intelligence | Not implemented | Not implemented | M2+ / TBD | A decision payload contains all required levels, sizing/risk fields, timestamps, versions and rationale; invalid risk/execution conditions yield WAIT/NO TRADE, not an eligible order. Numeric rules TBD. |
| HOLD/EXIT for an existing position | Trade Intelligence / Paper Trading | Not implemented | Not implemented | M2+ / TBD | Position-aware result references the position and explains HOLD/EXIT, risk changes and evidence; no broker order is placed. |
| Two independent next-candle colour predictions per completed 5-minute bar | Trade Intelligence / Charts | Not implemented | Not implemented | M2+ / TBD | For each completed bar and selected option, one underlying and one option output exist independently, each GREEN/RED/NEUTRAL with calibrated probabilities, timestamps, freshness and model version. |
| Event idempotency separate from prediction identity | Shared Intelligence | Not implemented | Architectural invariant documented; no prediction/event engine | M2+ / TBD | Replaying the same event does not duplicate processing; each distinct prediction has its own identity. Tests prove the identifiers and lifecycle are not conflated. |
| Underlying and option prediction identities separate | Trade Intelligence | Not implemented | Architectural invariant documented; no prediction records | M2+ / TBD | Underlying and option predictions can be independently queried/versioned and cannot overwrite or alias each other. |
| Candle colour separate from price movement | Trade Intelligence / Charts | Not implemented | Architectural invariant documented; no prediction models | M2+ / TBD | Contracts and UI show class and any price-movement forecast as distinct outputs; neither is derived or relabelled as the other. |
| Tradeability separate from directional prediction | Trade Intelligence / Option Chain | Not implemented | Mock chain has bid/ask/quantity/volume/OI only; no tradeability service | M2+ / TBD | Eligibility evaluates spread, liquidity, slippage, execution costs and data freshness independently and may reject a bullish/bearish prediction. |
| Explainable recommendations with support and contradiction | Trade Intelligence | Not implemented | No evidence/rationale service | M2+ / TBD | Each rationale cites source, timestamp and observed inputs; explicitly lists contradictory/missing evidence; LLM cannot add unsupported evidence or create a prediction. |
| Technical indicators, patterns and price action | Charts / Trade Intelligence | Not implemented | No technical-analysis module | M2+ / TBD | Indicator/pattern values are reproducible from identified input bars and versioned calculation rules; chart annotations expose provenance. Exact indicator set TBD. |
| News/events, fundamentals, sentiment and macro evidence | News & Events / Trade Intelligence | Not implemented | No news/fundamental/sentiment provider or contracts | M2+ / TBD | Evidence is source/time/affected-instrument attributed; stale/unavailable sources are disclosed; relevance/confidence policy is approved before use. |
| Greeks, IV, OI/change, strike/expiry and time decay | Option Chain | Not implemented | M1 chain lacks Greeks, IV and change in OI | M2+ / TBD | CE/PE strike rows show approved metrics, expiry/time context, provenance and freshness; values have defined source/calculation semantics. |
| Risk limits, sizing, stop/target and risk/reward validation | Trade Intelligence / Settings | Not implemented | No risk engine or user risk-profile API | M2+ / TBD | Risk limits are applied server-side; sizing and maximum loss are reproducible; trades outside limits are rejected. Numeric policies TBD. |
| Strategy authoring and evaluation | Strategy Lab | Not implemented | No strategy/backtest APIs | M2+ / TBD | Strategy definition/version is reproducible; evaluation reports data range, costs, assumptions and risk metrics; no unlabelled live performance. |
| Simulated manual order and position lifecycle | Paper Trading | Not implemented | No paper-trading service/models | M2+ / TBD | Only simulated orders are accepted; fills/costs and all lifecycle changes are auditable; no broker credentials or real orders are used. |
| Performance and outcome attribution | Performance | Not implemented | M1 captures some market snapshots/audit, not trade/model outcomes | M2+ / TBD | Results trace to signal, decision, input snapshot, strategy/model version and outcome; metric formula and time range are explicit. |
| Feedback, replay, experiments, `Why Not Trade`, missed opportunities, validation/promotion/rollback | Learning Hub | Not implemented | No feedback/experiment/model registry integration; MLflow is target only | M2+ / TBD | Feedback/replay are reproducible; model changes have recorded evaluation, approval, promotion and rollback evidence. Gates TBD. |
| Configurable market/risk/strategy/alert settings | Settings | No Settings UI | Identity APIs exist; preference/risk APIs do not | M2+ / TBD | Settings persist per user, are authorized/audited, and affect only the intended user/session. |
| Alerts and acknowledgement | Alerts | Not implemented | No alert rules, events or delivery API | M2+ / TBD | Alerts show source/time/severity and support authorized acknowledge/dismiss; stale and delivery failures are visible. Channels/thresholds TBD. |
| Historical/mock data provenance and outcome capture | Shared Data / Learning Hub | Foundation shows `MOCK DATA`; no research view | Mock market APIs and snapshots exist; no prediction/trade outcome capture | M2+ / TBD | Every simulated value remains visibly MOCK/DEMO through storage, API, chart and export; lineage is preserved. |
| Two-second P95 and parallel independent inference | Shared Intelligence | Not implemented | Target documented; no inference engine or benchmark | M2+ / TBD | Independent inference tasks can run in parallel; measured P95 is at or below two seconds for an agreed workload/environment with reportable evidence. |
| Authentication, authorization, user isolation, auditability | Shared / Settings | No login/settings UI | M1 identity, session, MFA, roles, RLS and audit foundation implemented | M1 foundation; maintain in all milestones | Cookie/CSRF/MFA/session rules remain intact; app ownership and DB RLS both reject cross-user access; audit records retain actor and trace identity without secrets. |
| Human-only execution; no real-money orders or live broker API | Paper Trading / Platform | No trading UI | No broker integration in M1 | All current development stages until explicitly reapproved | Static/config/source and integration checks show no live broker connection or real-order path; simulated/manual workflow is clearly labelled. |

## Cross-check against the available plan and implementation

The available `docs/architecture-baseline.md` agrees with this specification on the two-second P95 target and parallel independent inference, distinct event and prediction identities, separate underlying and option prediction identities, separation of candle colour from tradeability, secure cookie/session/CSRF/MFA behavior, ownership plus transaction-local RLS, attributable audit events, and the mock-only/no-broker/no-real-order current-stage boundary. Those decisions are retained above. The baseline explicitly defers exact identity fields and persistence semantics to the Detailed Implementation Plan; this specification does the same.

The current M1 implementation is a foundation, not a conflict with the broader product: the frontend is a status shell; the API provides health, identity, and mock market-data persistence; and no product research modules, inference engines, tradeability/risk engines, paper trading, learning, or live integrations exist. The mock option-chain API currently lacks Greeks, IV, and change in OI, which are recorded as future requirements. The ML stack is an approved target, not an M1 dependency. The two-second target is not claimed as achieved. GitHub CI passed for commit `a8e18ff` (run `45080879346`) after generating Next.js types before TypeScript checking.

No conflict with the supplied master brief was found. A complete conflict audit against the original Detailed Implementation Plan cannot be certified until that source document and the referenced full UI/UX blueprint are available; their absence is an explicit traceability gap, not evidence that no other approved requirements exist.

## Open decisions required before implementation planning is final

1. Original approved Detailed Implementation Plan and full UI/UX blueprint, to verify exact wording, screens, acceptance criteria, identity fields and milestone sequence.
2. Per-module screen wireframes, exact navigation placement, responsive breakpoints, typography and approved design-token values.
3. Market calendar/time zone, data vendors/source rights, news/event sources, freshness thresholds, and historical-data coverage.
4. Indicator/pattern catalogue; prediction labels, calibration and validation protocol; model/version lifecycle and promotion/rollback gates.
5. Execution fee/slippage assumptions, option eligibility rules, and numeric capital/risk limits.
6. Strategy/backtest and performance metric definitions; paper fill/slippage model; alert channels and thresholds.
7. Exact two-second P95 benchmark workload/environment and API contract/versioning policy.

These are specification gaps, not permission to implement guessed defaults. Resolve them against the source plan or obtain explicit product approval before dependent work.

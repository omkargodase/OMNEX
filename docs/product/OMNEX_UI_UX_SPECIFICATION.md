# OMNEX UI/UX and Design System Specification

**Design intent:** A premium professional trading/research terminal for Indian options markets. The source directory contains two dashboard images, which are visual references only. Neither image is a complete dashboard specification or a blueprint for the other screens.

## Experience principles

- Use a dark navy foundation, electric-blue and neon-cyan accents, green for positive/bullish information, and red for negative/bearish information. Keep surfaces, borders, type, spacing, tables, and cards consistent. Exact color values, fonts, scales, and breakpoints remain **TBD** because the source images do not specify tokens.
- Favor legible market data density, aligned numeric columns, clear units, visible timestamps, and restrained decoration. Use subtle transitions; avoid gratuitous gradients, motion, and generic SaaS dashboard patterns.
- Responsive layouts must preserve instrument identity, data provenance, units, and risk context at every width. Define mobile/tablet behavior in wireframes before implementation.
- Never make a simulated value look live. Display `MOCK`/`DEMO` adjacent to simulated data and preserve the label in charts, tables, detail views, exports, and paper-trade flows.
- Distinguish prediction, recommendation, and trade eligibility visually and semantically. Do not use a single green/red indicator to imply all three.
- Do not expose empty navigation destinations as completed modules. Activate a module only when its meaningful workflow and data states are implemented; otherwise omit it from production navigation or clearly mark it as unavailable in an explicitly approved preview.

## Shared application structure

The following is a planning hierarchy, not a locked layout: (1) persistent product navigation for the twelve modules; (2) a market-context header for selected underlying, session/time, and service/data status; (3) module workspace with a clear title and primary task; (4) supporting detail/evidence panels; (5) consistent notices for source, timestamp, freshness, and `MOCK`/`DEMO`. Exact placement, persistence rules, and compact/mobile navigation await the original blueprint.

## Source dashboard image references

| Reference | Visual cues to preserve as direction | Non-binding or conflicting content |
|---|---|---|
| `source/ui-references/a_detailed_cinematic_dark_themed_trading_dashboar.png` | Dark navy terminal, cyan/blue structure, green/red market color, chart and dense evidence cards, separate underlying/option next-candle cards, trade rationale, setup and position timeline. | The left navigation uses older labels (`Candle Intelligence`, `Trade Signals`, `Positions`, `Trade Journal`, `Backtest`) and omits modules. `Live Market`, `LIVE SIGNAL: BUY`, prices, confidence, position/P&L are image content, not live-data or behavior requirements. |
| `source/ui-references/a_detailed_high_tech_dark_neon_ui_dashboard_for_o.png` | Denser multi-panel dashboard, approved twelve-module navigation names, market context, chart, option-chain/OI context, trade-plan and paper-performance visual hierarchy. | `Live Market`, displayed quotes, signal scores, AI insight, quantities/P&L, and all shown values are illustrative only. Its phrase “Smarter Signals. Better Trades.” does not replace the approved tagline “Smarter Signals. Better Decisions.” |

Use the approved module list and tagline from the product specification. Do not turn image prices, signal calls, confidence gauges, P&L or `Live Market` labels into hardcoded or live-looking UI. Display `MOCK`/`DEMO` wherever simulated data appears.

### Shared design-system roles

| Element | Required behavior |
|---|---|
| Navigation | Stable names/order from the product module list; active module is apparent; no dead destinations. |
| Market context | Identify instrument, exchange, timeframe, selected expiry/contract where relevant, and market/session time. Never imply an instrument is live when only mock data is available. |
| Provenance and freshness | Show source/provider, observation/as-of time, retrieval time where meaningful, and fresh/stale/unavailable state. The freshness thresholds are TBD. |
| Directional classification | GREEN/RED/NEUTRAL labels and calibrated probabilities are distinct from any price-movement forecast. Include model/version/time once available. |
| Tradeability | Separate eligibility panel/field for spread, liquidity, slippage, costs, and freshness. A directional color is not an eligibility badge. |
| Evidence | Group supporting and contradicting evidence; show source, timestamp, and unavailable/stale state. Avoid unsupported prose. |
| Risk | Present entry, stop, targets, position size, maximum loss, and risk/reward together where a recommendation exists; maintain units and contract/lot context. |
| Service state | Loading, empty, error, stale, and disconnected states have distinct text and actions. Errors expose a trace ID when available. |

## Screen structure and interactions

All screens below are intended product experiences. They are not currently implemented unless the status explicitly says otherwise. Their placement is conceptual until compared with the original blueprint.

| Module / screen | Information hierarchy | Primary user interactions | Data/API contract dependency |
|---|---|---|---|
| **Dashboard** | Market/session summary; selected indices; separate underlying and option prediction cards; recommendation and tradeability; risk/position and alert summaries; recent evidence. | Select NIFTY/BANK NIFTY/SENSEX; open a module/detail view; inspect prediction, decision, freshness, and source evidence. | Existing health, instruments, mock bars and chain only. Future dashboard aggregation, prediction, decision, tradeability, risk, position and alert contracts required. M1 shell currently shows connection state only. |
| **Trade Intelligence** | Instrument/contract context; prediction outputs; recommendation; setup/risk block; tradeability; supporting/contradicting evidence with source/time. | Compare underlying and option analyses; expand evidence; select WAIT/NO TRADE explanation; review HOLD/EXIT for an existing paper position. | Future independent prediction, recommendation, evidence, risk and tradeability contracts. No such APIs currently exist. |
| **Advanced Charts** | Main price/volume chart; timeframe/instrument controls; indicator/pattern overlays; linked option context; timestamp/provenance; prediction annotations when implemented. | Pan/zoom, select completed candle, toggle approved overlays, inspect source and values, compare underlying/selected option. | M1 mock five-minute bar API only. Future history/range, indicators, patterns, option linking, prediction annotation contracts required. |
| **Option Chain** | Underlying/expiry selector; CE and PE strike ladder; LTP/bid/ask/size/volume/OI; Greeks/IV/change in OI; freshness; separate execution-quality assessment. | Choose expiry/strike; compare CE/PE; sort/filter approved fields; open contract detail; inspect liquidity/cost and why a contract is not tradeable. | M1 mock chain and stored snapshots. Greeks, IV, change in OI, expiry semantics, liquidity assessment, execution-cost and freshness contracts are absent. |
| **Market Scanner** | Approved universe and filter controls; result table/rank; match reasons; freshness and eligibility; instrument detail links. | Set/reset filters; sort; open a result and inspect why it qualified or was rejected. | Future scanner criteria/query, market/options snapshots, explainability and tradeability contracts. Criteria and ranking rules TBD. |
| **Strategy Lab** | Strategy definition/version; entry/exit and risk rules; data range/assumptions; evaluation and comparison results. | Create/edit a draft, run historical evaluation, compare versions, inspect assumptions and risk. | Future strategy, backtest, historical-data, cost and experiment contracts. Exact strategy DSL and metrics TBD. |
| **Paper Trading** | Simulated account/capital; eligible setup; simulated order/position details; fills/costs; stop/target; activity/outcome timeline. | Manually submit/cancel simulated orders; manage simulated position and risk; review fill assumptions. Never submit a broker order. | Future paper account/order/fill/position, tradeability, snapshot and audit contracts. No such APIs currently exist. |
| **Performance** | Strategy/paper outcomes; returns and drawdown; execution costs; risk and model-performance panels; explicit period/benchmark. | Filter by period, strategy, instrument, and model; open trade/recommendation lineage; inspect metric definitions. | Future outcomes, snapshots, benchmark and metrics contracts. Formulae and periods TBD. |
| **Learning Hub** | Feedback queue; trade replay; `Why Not Trade`; missed opportunities; experiment/model history; validation and promotion/rollback evidence. | Submit feedback; replay a decision from its original snapshot; compare experiments; review/approve model lifecycle where authorized. | Future feedback, signal/decision/outcome, replay and model-registry contracts. MLflow is target architecture, not current integration. |
| **Alerts** | Active/history lists; severity, source, instrument, timestamp, delivery/read state; rule settings. | Configure approved rules/channels; acknowledge/dismiss; open related evidence. | Future alert rule/event/delivery/preference contracts. Thresholds and channels TBD. |
| **News & Events** | Event calendar/feed; affected instrument; source and publication/event/ingestion timestamps; relationship to analysis. | Filter by instrument/time/type; open source; compare event to market/prediction context. | Future news/event source, retrieval, relevance and evidence contracts. No provider exists. |
| **Settings** | Account/profile; MFA and active sessions; user permissions; market/chart preferences; approved risk profile; alert preferences. | Enroll/verify MFA; review/revoke sessions; edit authorized settings; see save/error result. | M1 registration/login/MFA/session APIs exist, but no Settings UI or preference/risk API. Preserve current cookie and CSRF architecture. |

## State and interaction requirements

Every data-dependent panel defines these states before implementation:

1. **Loading:** stable skeleton/layout; retain instrument and timeframe context; no fabricated values.
2. **Empty:** explain why there is no result and offer a relevant clear-filter/retry action where applicable.
3. **Error:** state what failed, keep unaffected panels usable, offer retry when safe, and show trace ID for support.
4. **Disconnected:** distinguish API/database/provider disconnection; do not present cached values as current.
5. **Stale:** show last observation and a visible stale age/state using an approved threshold; disable or flag dependent trade eligibility as required by approved rules.
6. **Mock/demo:** persistent `MOCK`/`DEMO` label at the point of use; never substitute simulated values silently for a missing provider.
7. **Success:** show source, timestamps, units, and the applicable model/strategy version; update behavior must be explicit.

Keyboard access, readable contrast, reduced-motion support, and semantic chart/table alternatives should be included in implementation acceptance; exact accessibility targets should be recorded in the UI blueprint when available.

## API and presentation contract boundary

The frontend consumes the FastAPI application through explicit typed contracts and the same-origin Next.js health route where appropriate. Current implemented routes are:

- `GET /health` (proxied by frontend `GET /api/health`).
- `GET /api/v1/instruments`.
- `GET /api/v1/instruments/{symbol}/bars` and mock bar capture/retrieval routes.
- `GET /api/v1/options-chain/{symbol}` and mock snapshot capture/retrieval routes.
- `/api/v1/auth/*` registration, login, refresh, logout, current identity, MFA, sessions, and access check routes.

The Detailed Implementation Plan supplies planned API paths; retain those paths rather than inventing alternatives. M2 analysis contracts are `GET /api/v1/analysis/{symbol}/technical`, `GET /api/v1/analysis/{symbol}/candles`, `GET /api/v1/analysis/{symbol}/news`, `GET /api/v1/analysis/{symbol}/fundamentals`, and `GET /api/v1/analysis/{symbol}/sentiment`. Instrument/contract dependencies include `GET /api/v1/instruments/{symbol}` and `GET /api/v1/options-contracts/{symbol}/{expiry}`. M1 currently implements only a subset of the planned paths. Future contracts must define ownership/authorization, trace ID, timestamps, provenance/freshness, `MOCK`/`DEMO` metadata, pagination/filtering, validation, and error semantics before their screens are built. UI must never hardcode data that resembles live markets.

## Screens that still lack detailed specifications

The source plan provides module behavior, data contracts, explanation sections, and two dashboard images; it does not provide complete wireframes or screen interaction specifications. Status by screen:

| Screen | Available detail | Still required before implementation |
|---|---|---|
| Dashboard | Two non-binding visual references; broad dashboard information and data requirements. | Approved wireframe, panel priority/layout, exact navigation, responsive behavior, interactions, loading/empty/error states and data contracts. |
| Trade Intelligence | Twelve required explanation sections, decision fields, entry/position rules, evidence and risk requirements. | Screen hierarchy, evidence disclosure, decision lifecycle, interaction states and responsive/detail behavior. |
| Advanced Charts | Indicators/pattern catalog and chart cues in dashboard images. | Chart controls, timeframe/history behavior, overlays, linked option views, annotations, accessibility and error states. |
| Option Chain | Required option metrics and contract-selection rules; visual cue in dashboard references. | Chain layout, expiry/strike selection, sorting/filtering, depth display, refresh/staleness behavior and interactions. |
| Market Scanner | Product purpose and future market/evidence dependencies. | Filter catalogue, result ranking, match explanations, screen layout and interaction/error states. |
| Strategy Lab | Product module named; strategy and learning concepts appear in source plan. | Its workflow, strategy definition UI, evaluation screens, scope and milestone are not specified. |
| Paper Trading | Order/fill/position/cost lifecycle and safety requirements. | Account, order ticket, fill/partial-fill, position-management and confirmation/rejection screens. |
| Performance | Source metrics for profitability, execution, decision and prediction quality. | User-facing metric layout, filters, comparison behavior, definitions/help and empty states. |
| Learning Hub | Four metric groups and candidate promotion/approval/rollback workflow. | Feedback/replay/experiment screens, reviewer permissions, approval UX and model comparison layout. |
| Alerts | Product module only; no detailed alert specification. | Rule creation, channels, severity, acknowledgement, delivery failures and history screens. |
| News & Events | Required provenance, relevance, deduplication, conflict and unavailable states. | Feed/calendar layout, filters, source inspection and evidence-to-analysis interactions. |
| Settings | Identity, security and user-specific configuration requirements. | Profile, MFA, sessions, permissions, risk/preferences screens and confirmation/error interactions. |
| Registration, login, MFA and session management | API/security requirements in the source plan. | Complete authentication/onboarding, challenge/recovery, session revocation and re-authentication screens. |

The dashboard images therefore make the dashboard visually referential, not fully specified. Trade Intelligence has the most detailed content contract, but still lacks a complete screen specification. No screen should be represented as approved beyond the requirements listed in its source contract.

## Visual and interaction acceptance checklist

- A screen uses the approved navy/blue/cyan financial-terminal language consistently and remains legible at approved target widths.
- Instrument, exchange, timeframe, units, source, timestamp, freshness, and data mode are unambiguous wherever data appears.
- Prediction class/probability, price movement, recommendation, risk, and tradeability are separate fields and visual regions.
- Supporting and contradicting evidence can be inspected with source/time; missing evidence is explicit.
- Loading, empty, error, disconnected, stale, and MOCK/DEMO states are individually verified.
- All primary controls have observable loading/result/error behavior and respect identity, permission, and CSRF rules.
- No placeholder navigation is represented as a completed module; no visual or interaction implies a real broker order.

## Specification gaps to reconcile

The exact approved color values, typefaces, component inventory, navigation placement, screen wireframes, responsive breakpoints, chart library/interaction requirements, and accessibility conformance target are absent from the source materials. The screen table above records the remaining module-specific gaps. Resolve them in screen specifications before implementing those screens; do not treat the visual references as implied acceptance criteria.

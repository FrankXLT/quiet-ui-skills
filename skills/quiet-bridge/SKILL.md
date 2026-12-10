---
name: quiet-bridge
description: Asymmetric communication skill translating engineering data across 7 audience lenses, 3 decision tempos, and schema-bound form contracts with connection receipts, WF-11 wiring gates, and Murder Board audits.
license: Apache-2.0
compatibility: Pure Python >=3.10 stdlib; optional local loopback Chrome CDP auditing via selenium and pillow.
---

# Quiet UI Pillar 3 (`v9.9.2`) — Directional Translation & Provenance

Quiet UI Pillar 3 governs audience-targeted translation, elimination of presenter bias, schema-bound data provenance, and adversarial red-teaming across **7 audience lenses**, **3 decision tempos**, and **3 developmental rigor levels (`L1`–`L3`)**.

---

## 1. Asymmetric Communication Vector, L1–L3 Lenses & Decision Tempos

Technical communication is directional. Presenters routinely overload artifacts with raw internals while omitting the decision proof the receiver needs:

$$\vec{V} = \text{Presenter Source} \longrightarrow \text{Audience Lens} \times \text{Decision Tempo} \times \text{Rigor Level } (L_1\text{–}L_3)$$

| Rigor / Tempo Axis | Scope & Audience Contract | Required Proof & Framing |
| :--- | :--- | :--- |
| **`L1` Conceptual** | Consumer, early learner, executive overview | Plain-language causal model, calibrated human anchors, zero ungrounded jargon |
| **`L2` Operational** | Technician, systems lead, educator walkthrough | Functional interface states, parameter tables, pinouts/ICDs, interactive what-if inputs |
| **`L3` Metrological** | Discipline engineer, peer audit, capstone lab | Authentic NIST/SI units, $\pm 1\sigma$ / 95% CI bounds, discrete scatter vs. fitted model |
| **`5–15s` Tactical** | Live incident / floor anomaly triage | Go/no-go redlines, `CMD vs ACT`, interlocks, `ARM -> EXECUTE` guarded steps |
| **`1–3m` Executive** | Gate review & resource disposition | BLUF disposition above physical proof, critical-path float, abort criteria |
| **`10–45m` Deep Dive** | Peer engineering & statistical signoff | Full parameter blocks, opt-in Dev X-Ray / `Plot \| Table \| JSON` auditability, reproducible derivations |

---

## 2. Numerical Conservation Law & 4 Universal Invariants

When projecting a system across audience lenses or across Web Brief, `16:9` Slide Deck, and Print Handout outputs, underlying truth (parameters, sample size `N`, limits, timestamps, equal-chance baselines) MUST derive from verified fields mapped in [data-grounding-and-widget-binding.md](../quiet-ui/foundation/data-grounding-and-widget-binding.md), [public-data-and-storytelling.md](../quiet-ui/foundation/public-data-and-storytelling.md), and [forms-states-and-resilience.md](../quiet-ui/foundation/forms-states-and-resilience.md).

- **Conservation Rules**: Presentation alters framing and jargon density—never fabricated numbers, dead-end zero-states, fake progress tracks on unbounded totals, cyclical sums across days, or cross-pool target borrowing.
- **Honest Provenance Hygiene**: Evaluate pricing/quota comparisons per `effective_from` rate epoch, alias public showcase slugs with `SHA-256[:12]`, disclose `Warming up — N samples collected` when `N < 10`, retain stale cache visibly on upstream timeout, and pair plain titles (`"Activity by Hour of Day"`) with `currentColor` `<svg>` icons instead of chrome emojis.
- **4 Universal Audience Evaluation Invariants** across all **6 Domain Clusters** (Clinical & Life Sciences; Cloud/Cyber/AI Ops; Industrial Grid & Manufacturing; Automotive/Hardware/Field Test; Civic Finance & Public Data; Earth Science & STEM Education):
  1. **Baseline & Corridor**: Anchor every readout in a policy-date-scoped band (`healthy vitals`, `UCL/CL/LCL`, policy envelope) without retroactive grading.
  2. **Epistemic Provenance**: Separate discrete measurements ($\pm 1\sigma$ / 95% CI) from fitted models; flag warmup (`N < 10`) and stale feeds.
  3. **Margin & Consequence**: Expose headroom (`CMD vs ACT`, $C_{pk}$, error-budget burn, runway) directly without mental math.
  4. **Actionable Disposition**: Bind quantitative state to calibrated recovery or confirmation (`>= 7s` Undo Toast, `ARM -> EXECUTE`, or `<dialog closedby="any">`).

---

## 3. Schema-Bound Read-Only Form Binding, Anti-Retrofit & Dev X-Ray

To eliminate freehand UI formula drift, silent orphan controls, and unverified charts between backend telemetry and audience lenses, every analytical view MUST enforce two binding contracts without cluttering end-user screens:

### 3.1 Schema-Bound Read-Only Form Contract
Scalar readouts, non-modal inspector drawers, and chart backing payloads MUST share **one** backend JSON Schema / OpenAPI / Pydantic contract (`urn:quiet-ui:schema:v9:*`):
- **React + TypeScript**: Derive zero-runtime types from OpenAPI/Pydantic JSON Schema + Zod validation, and hydrate even read-only summary panels and drawers via `useForm({ values: validatedPayload, resolver: zodResolver(Schema) })`. Read every metric strictly by typed field path (`watch(...)` / `<output>`), enabling seamless promotion from read-only readout to interactive what-if editor.
- **Vanilla HTML / Python / Go**: Bind read-only scalar summaries with `<form class="va-schema-form" data-schema="..." data-producer="...">` and `<output name="..." data-field-path="...">` hydrated from one validated server/CLI JSON payload.

### 3.2 Anti-Retrofit Rule, Zero-Chrome Default (`backing_ui="none|table|tabs"`) & Dev X-Ray
- **Anti-Retrofit Rule**: AI coding agents applying or upgrading Quiet UI MUST NEVER remodel existing or end-user views into `Plot | Table | JSON` cards or inject visible `.va-connection-receipt` banners unless the user explicitly asks for a multi-view developer/portal card (`--backing-ui tabs` / `backing_ui="tabs"`).
- **Zero-Chrome Default & Dev X-Ray**: `compile_evidence.py` and `wrap_takeaway_card` default to `backing_ui="none"` (clean visual + headless `data-producer`/`data-schema`/`data-backing-kind`/`qe-export-payload`), with `--backing-ui table` for clean end-user table toggles and `--backing-ui tabs` reserved for Studio/Component Library/developer portals. Dormant **Dev X-Ray** (`0px` layout shift; toggled via `?quiet_inspect=1`, `Alt+Shift+I`, or Studio `X-Ray` via `window.QuietInspect.register(el, spec)`) supports 5 native formats (`dto`, `table`, `markdown`, `form`, `solver`), renders the 4-fact receipt (`Backend Producer`, `Schema`, `Wired Inputs`, `Freshness & Sample Count`) in an on-demand popover, and copies via `Copy Backing`.
- **Physical Control Scoping**: Every filter, dropdown, range selector, or chip strip MUST live inside—or share a direct hairline `.va-pane-hdr` or `.va-side-rail` with—the exact container/plot it mutates. Never ship silent global topbars that mutate only one hidden sub-table or ignore nearby charts.

---

## 4. Behavioral-Only WF-11 Three-Pass Wiring Gate

Before releasing any translated interface to external stakeholders or Murder Board signoff, execute **WF-11** sequentially (clean `backing_ui="none"` screens pass with ZERO errors/warnings; 3-stop DOM panel checks apply only when `data-backing-ui="tabs"` is explicitly enabled):

| Pass | Verification Scope | Hard Block Failure Condition |
| :--- | :--- | :--- |
| **Pass 1 — Static Handler & Schema Parity** | Handler listeners, scalar `<output>` fields, non-modal drawer bindings, and headless `qe-export-payload` | Dead `href="#"`, stub handlers, freehand JSX formula drift, unvalidated field paths, or inline mock fixtures |
| **Pass 2 — Physical Control Scoping & Backing** | Scoped filters, `.va-schema-form` paths, and (when `data-backing-ui="tabs"`) 3-stop DOM & 4-fact receipt | Silent global topbar mutating hidden sub-tables, or `tabs` mismatch (`KPI != Sum(Plot) != Table != JSON`) |
| **Pass 3 — Live CDP Causal & Layout Audit** | Causal perturbation + `390px`/`900px`/`1440px` desktop table fit and [adversarial-murder-board.md](protocols/adversarial-murder-board.md) | `[CAUSAL_PERTURBATION_NOOP]`, desktop table overflow, or failed Murder Board redline |

---

## 5. Progressive-Disclosure Architecture & File Router

Load ONLY the specific lens, tempo, and protocol guides matching your active delivery:

### The 7 Foundational Audience Lenses
- [lenses/technician-and-operator.md](lenses/technician-and-operator.md): Connector pinouts, interlocks, override switches, go/no-go redlines, and runbook step bindings.
- [lenses/discipline-engineer.md](lenses/discipline-engineer.md): First-principles physics, governing equations, Allan deviation $\sigma_y(\tau)$, $\pm 1\sigma$ corridors, and residuals.
- [lenses/project-systems-engineer.md](lenses/project-systems-engineer.md): Interface control documents (ICDs), trust enclaves, PPSM matrices, and cross-subsystem margins.
- [lenses/program-manager.md](lenses/program-manager.md): Critical path deltas, earned value, cost/schedule variance, and risk decision trees.
- [lenses/consumer-and-common-reader.md](lenses/consumer-and-common-reader.md): Plain-language human anchors, direct action paths, and calm status indicators.
- [lenses/educator-and-mentor.md](lenses/educator-and-mentor.md): Concept-before-symbol pacing, prerequisite DAG anchoring, worked derivations, and interactive what-if parameters.
- [lenses/student-and-learner.md](lenses/student-and-learner.md): Cognitive Speed Limit scaffolding, structured experimental reporting, plain glossaries, and authentic NIST units.

### The 3 Orthogonal Decision Tempos
- [tempos/tactical-seconds.md](tempos/tactical-seconds.md): 5–15 second anomaly triage, live execution checklists, and emergency interlocks.
- [tempos/executive-minutes.md](tempos/executive-minutes.md): 1–3 minute gate compression in the leader's native discipline with preserved units and abort limits.
- [tempos/analytical-deep-dive.md](tempos/analytical-deep-dive.md): 10–45 minute peer-reviewed evidentiary proof with full parameter blocks.

### Active Translation & Red-Team Protocols
- [protocols/grill-me-audience-intake.md](protocols/grill-me-audience-intake.md): `.quiet-ui.md`-first 5-question pre-build interrogation clarifying audience, tempo, medium, and persistence across sessions.
- [protocols/adversarial-murder-board.md](protocols/adversarial-murder-board.md): Role-specific red-team rubrics with pass/block criteria for Chief Engineers, PMs, ATOs, and Master Educators.
- [protocols/review-room-dual-layer.md](protocols/review-room-dual-layer.md): Upper executive gate disposition band paired directly above lower physical evidence proof.

---

## 6. Integration with Complementary Pillars & Pre-Ship Signoff
- **Delivery Mediums**: Consult [quiet-ui](../quiet-ui/SKILL.md) to package the translated view into the physical display surface (`M1` Print, `M2` 16:9 Deck, `M3` Workbench, `M4` HUD) with zero chrome self-badges.
- **Quantitative Compilers**: Consult [quiet-evidence](../quiet-evidence/SKILL.md) to generate the calibrated figures, `1–2–5` ticks, and discrete vs. fitted bounds supporting the audience's unit of proof.
- **Execution Order**:
  1. Run `.quiet-ui.md` audience/tempo intake (`grill-me-audience-intake.md`).
  2. Bind shared backend schema contracts (`data-grounding-and-widget-binding.md`) across scalar `<output>` forms and figures using the Anti-Retrofit zero-chrome default (`backing_ui="none"`, `--backing-ui table|tabs` only on explicit request) plus dormant Dev X-Ray (`window.QuietInspect.register`).
  3. Clear **WF-11** Passes 1–3 and verify dual-layer executive-to-evidence parity (`review-room-dual-layer.md`) before release.

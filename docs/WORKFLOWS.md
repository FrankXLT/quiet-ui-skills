# Quiet UI v9.9.2 — Master Engineering Workflows & Architecture

> **Document Class**: Authoritative Architecture Specification  
> **Target Version**: Quiet UI v9.9.2 (`3-Pillar Unified Continuum`)  
> **Standards Basis**: NIST SP 811, FDA IEC 62366, ISA-101 / NRC NUREG-0700, NIST AI RMF 100-1, SAE J1939, NAVAIR FTM-108, NASA-STD-3001, GAO/USWDS, NAEP/Census ACS

---

## 1. The 3-Pillar Compositional Philosophy

Quiet UI v9.9.2 abandons rigid monolithic page templates and artificial walls between "diagrams" and "dashboards." Instead, any user-facing interface, monograph, console, or report—across **Clinical Care & Life Sciences, Cloud/Cyber/AI Ops, Industrial Grid & Manufacturing, Automotive & Embedded Hardware, Civic Finance & Public Data, and Earth Science & STEM Education**—is decomposed into three strictly orthogonal concerns:

```
QUIET UI v9.9.2 ──► Pillar 1: quiet-ui (Delivery Mediums) + Pillar 2: quiet-evidence (Metrology & Data) + Pillar 3: quiet-bridge (Presenter -> Audience Vector)
```

1. **Pillar 1 — Qualitative Delivery Medium Physics & Shells (`skills/quiet-ui/`)**: Manages optical constraints, viewing distance, and chromatic rations across seven mediums (`Paper/Print` M1, `Editorial Web` M2, `Stateful Web App` M3, `Walk-Up Terminal` M4, `Ambient Kiosk` M5, `Collimated Optical HUD` M6, `Transparent Window Overlay` M7) via four semantic budgets (*Archival Proof* 90% neutral ink, *Pedagogical Flow*, *Decision Contrast*, *Quiet Cockpit* monochrome nominal state grounded in `ISA-101`, `FDA IEC 62366`, and `NASA-STD-3001`), plus zero-`!important` `@layer` CSS and shells (`N0`–`N4`).
2. **Pillar 2 — Unified Quantitative Evidence & Metrology (`skills/quiet-evidence/`)**: Governs data fidelity and unit calculus across six modalities (*Scalars & Gauges*, *Tables & Matrices*, *Bitfields & Registers*, *Analytical & Spectral Plots*, *Waveforms & Timing*, *Schematics & Topologies*) and three rigor levels (`L1 · Orientation`, `L2 · Governance & Architecture`, `L3 · Physical, Clinical & Metrological` with NIST $1\text{--}2\text{--}5$ intervals, log-decade ticks, Shewhart SPC `UCL/CL/LCL`, $\pm 1\sigma$/95% CI bands), compiled deterministically from `urn:quiet-ui:schema:v9:*` JSON specs.
3. **Pillar 3 — Directional Presenter-to-Audience Bridge & Murder Board (`skills/quiet-bridge/`)**: Models communication across **6 Universal Domain Clusters (26 views)** (`Presenter Source` &rarr; `Audience Lens` $\times$ `Decision Tempo`), seven audience lenses (*Technician/Operator*, *Discipline Engineer*, *Project/Systems Engineer*, *Program Manager*, *Consumer/Common Reader*, *Educator/Mentor*, *Student/Learner*), three tempos (*Tactical* 5–15s, *Executive* 1–3m, *Analytical* 10–45m), *"Grill Me" Intake*, *Adversarial Murder Board*, *Review-Room Dual-Layer Pattern*, and the **4 Universal Audience Evaluation Invariants**: (1) **Baseline & Corridor** (`UCL/LCL`), (2) **Epistemic Provenance** (measured vs. analytical fits vs. stale), (3) **Margin & Consequence** (`CMD vs ACT`, `C_pk`), (4) **Actionable Disposition** (`ARM -> EXECUTE`).

## 2. Workflow WF-01 (Workflow A) — New Interface / Document Intake

`[User Prompt] ──► Gate 1: Bridge Intake ──► Gate 2: Medium Lock ──► Gate 3: Evidence Spec ──► Gate 4: Murder Board`

### Step 1. Audience Intake ("Grill Me" Protocol)
Before touching HTML or CSS, execute the 3-question intake interrogation:
1. **Audience Lens**: *Technician / Operator* (pinouts, interlocks, redlines) | *Discipline Engineer* (governing equations, residuals, $\pm 1\sigma$) | *Project / Systems Engineer* (interface boundaries, verification matrices, margins) | *Program Manager* (critical path, earned value, risk corridors, cost variance) | *Consumer / Common Reader* (plain-language anchors, direct CTAs) | *Educator / Mentor* (concept-before-symbol, prerequisite DAG, worked derivations) | *Student / Learner* (Cognitive Speed Limit scaffolding, apparatus schematics, NIST units).
2. **Decision Tempo**: *Tactical (5–15s)* anomaly triage/checklist | *Executive (1–3m)* gate compression in native discipline | *Analytical (10–45m)* full evidentiary proof.
3. **Delivery Medium**: Print (`M1`), desktop (`M2`/`M3`), walk-up POI (`M4`), ambient wall (`M5`), or optical HUD (`M6`/`M7`).

### Step 2. Data-to-Widget Binding, Medium & Chromatic Lock
Inspect real backend schemas and emit the **Pre-Edit Output Contract** (`skills/quiet-ui/foundation/data-grounding-and-widget-binding.md`):
- **Data-to-Widget Binding Map**: Exact source field, physical unit, omitted absent sub-slots (`target == null`), and `Warming up — N samples collected` fallback when `N < 10`.
- **Medium & Shell**: `M1`–`M7`; shell `N0` (undecorated stage), `N1` (left rail/drawer), `N2` (top bar), `N3` (composite), or `N4` (mobile bottom dock).
- **Chromatic Purpose Budget**: *Archival Proof* ($\ge 90\%$ neutral ink, single accent), *Pedagogical Flow* (thematic process tints), *Decision Contrast* (muted baseline vs. focal branch), or *Quiet Cockpit* (monochrome nominal; amber/crimson strictly for active excursions).
- **Container Geometry**: Concentric radii $\text{radius}_{\text{inner}} = \max(0, \text{radius}_{\text{card}} - \text{padding})$.

### Step 3. Quantitative Evidence Modeling
Consult `skills/quiet-evidence/` for every plot, table, gauge, or schematic: formulate governing equations and NIST SP 811 units, lock `L1`/`L2`/`L3` rigor, verify sample size `N` and policy effective dates, emit `urn:quiet-ui:schema:v9:<modality>` JSON, and compile via `compile_evidence.py` or `window.QuietSvgLayout` (`quiet-svg-chart-layout.js`) so ticks, gutters, wrapping, and halos never collide.

### Step 4. Adversarial Murder Board Audit
Run the Murder Board rubric matching the audience lens; block delivery if any redline triggers (data-slot fabrication, cross-pool borrowed targets, missing units, ungrounded Bezier splines, amber status during nominal states, or desktop table truncation).

## 3. Workflow WF-02 (Workflow B) — Multi-Audience Distillation & Numerical Conservation

Quiet UI v9.2 enforces the **Numerical Conservation Law** so executive, engineering, and operator views never drift:

> **Numerical Conservation Invariant**: When distilling one primary system or incident into multiple audience views, the underlying physical truth (parameters, sample rates, abort limits, timestamps, and citations) MUST derive from a single canonical JSON dataset and explicit Data-to-Widget Binding Map. Presentation alters only framing, compression tempo, and coordinate density—never the underlying numbers or unbacked targets.

- **Canonical JSON Truth** &rarr; *Operator (Tactical)*: limit redlines, interlock overrides, pinout callouts | *Executive (Minutes)*: net margin, critical path, variance, Go/No-Go matrix | *Discipline Engineer (Proof)*: log-decade Allan deviation, residuals, $\pm 1\sigma$ CI, calibration temperature.

### Multi-Audience Projection Matrix

| Audience Lens | Primary Unit of Proof | Essential Visual Modality | Information Scrubbed |
| :--- | :--- | :--- | :--- |
| **Operator** | Relay interlock states, dB margin | Waveforms (M5) & Schematics (M6) | Multi-year budget variance, academic citations |
| **Discipline Eng** | Allan deviation $\sigma_y(\tau)$, $\pm 1\sigma$ bands | Analytical Plots (M4) & Bitfields (M3) | High-level marketing summaries, vague trendlines |
| **Systems Eng** | Interface control margins, PPSM tables | Structured Matrices (M2) & Schematics (M6) | Low-level transistor physics, vendor pitch decks |
| **Program Manager** | Critical path variance, risk envelope | Gauges (M1) & Decision Tables (M2) | Uncalibrated raw telemetry sweeps, debug registers |
| **Common Reader** | Physical safety status, simple impact | Plain Gauges (M1) & Linear Flows (M6) | Hexadecimal offsets, raw logarithmic calculus |
| **Educator & Mentor** | Step-by-step DAG progression, worked derivations | Parametric Schematics (M6) & Interactive Sweeps (M4) | Unanchored symbolic formulas without intuition |
| **Student & Learner** | Controlled experiment variables, apparatus schematics | Scaffolding Plots (M4) & Structured Glossaries (M2) | Unexplained jargon, compressed multi-step jumps |

---

## 4. Workflow WF-03 (Workflow C) — Screen-to-Paper Dual Physics (`@media screen` <-> `@media print` / `@page`)

Quiet UI documents are authored in standard semantic HTML, but behave as dual-physics systems across screen and print mediums:

| Feature / Attribute | Screen Mediums (`M2`, `M3`, `M4`) | Paper & Print Medium (`M1`) |
| :--- | :--- | :--- |
| **Shell Navigation** | Interactive topbars, rails, drawers, tabs (`N1–N4`) | Completely stripped (`display: none;`) |
| **Viewport Bounds** | Fluid `100vw`, `100dvh`, container queries | Fixed `@page { size: letter portrait; margin: 15mm; }` |
| **Color Surfaces** | Dark, dark-paper, paper, white themes | High-contrast black ink on white/paper surface |
| **Grid Lines** | Muted hairlines (`var(--border-hairline)`) | Fine printable interpolation grid ($1\text{--}2\text{--}5$ ruler) |
| **Interactive Elements**| Hover tooltips, scrubbable cursors, accordions | Unrolled multi-slide strips, static callouts |
| **Test Conditions** | Collapsible drawer or modal inspect dialog | Explicit inline tabular metadata header block |

### The CSS Implementation Rule
All shell navigation and interactive dock elements are scoped inside `@layer shell`. In `src/css/01-stage-and-containers.css`, the print media block cleanly unrolls the content:

```css
@page {
  size: letter portrait;
  margin: 15mm 15mm 20mm 15mm;
}
@media print {
  @layer utilities {
    body {
      background: #ffffff;
      color: #0f172a;
    }
    .va-shell-topbar,
    .va-shell-rail,
    .va-shell-bottomdock,
    #va-studio-bar,
    .va-interactive-cursor {
      display: none;
    }
    .va-prose,
    .v9-stage-inner,
    .va-editorial-article,
    .va-question-brief {
      max-inline-size: 100%;
      box-sizing: border-box;
      padding-inline: max(1.5rem, 24px);
    }
    .va-card,
    .va-panel-tonal {
      break-inside: avoid;
      border: 1px solid #cbd5e1;
      background: #ffffff;
    }
    .va-table-wrap {
      overflow: visible;
    }
    .va-test-condition-block {
      display: table;
      inline-size: 100%;
      margin-block-end: 1rem;
      border: 1px solid #94a3b8;
    }
  }
}
```

---

## 5. Workflow WF-04 (Workflow D) — Review-Room Dual-Layer Pattern

In critical engineering reviews (Flight Readiness Reviews, Key Decision Points, and Incident Tiger Teams), program managers and chief engineers sit in the same room. A dashboard catering to only one audience triggers failure: executives get lost in raw traces, while engineers distrust simplified summaries.

Quiet UI formalizes the **Review-Room Dual-Layer Pattern**:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ UPPER LAYER: Executive & Program Gate Disposition Band (Decision Tempo: 1-3 Minutes)            │
│ ┌──────────────────────────┐ ┌──────────────────────────┐ ┌───────────────────────────────────┐ │
│ │ Disposition: GO (Pass)   │ │ Net Timing Margin: 18.6ps│ │ Critical Path Impact: 0 Days (On) │ │
│ └──────────────────────────┘ └──────────────────────────┘ └───────────────────────────────────┘ │
│ Recommendation: Authorize cutover to DWDM Grandmaster ring based on verified SLA compliance.    │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ LOWER LAYER: Discipline Engineering & Physical Evidence Proof (Decision Tempo: 15-45 Minutes)   │
│ ┌───────────────────────────────────────────────────────┐ ┌───────────────────────────────────┐ │
│ │ Modality 4: Modified Allan Deviation σ_y(τ) [L3]      │ │ Modality 5: Quad-Channel HIL Wave │ │
│ │ - Log-decade τ ∈ [1, 10⁴]s with ±1σ confidence bands  │ │ - 200ms sweep, 142ms cursor lock  │ │
│ │ - Test conditions: 193.4 THz, 293.15 K, 62.5 Msps     │ │ - Real-time BCJR LLR & Piezo Verr │ │
│ └───────────────────────────────────────────────────────┘ └───────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Upper Layer (Executive Gate Band)**:
   - Occupies the top $180\text{--}240\,\text{px}$.
   - Displays concise BLUF disposition (GO / CAUTION / NO-GO), quantitative margin ($+18.6\,\text{ps}$ safety buffer), critical path delta, and risk trade-space.
   - Preserves actual engineering units on all numbers.
2. **Lower Layer (Evidentiary Proof Stage)**:
   - Occupies the primary stage below.
   - Displays the uncompromised L3 physical data: spectral plots, HIL waveforms, and finite state machines proving the executive claim.
   - Provides full parameter blocks and mathematical provenance.

---

## 6. Workflow WF-05 (Workflow E) — Clean-Room Open-Standards Schematic & Starter Customization Flows

Quiet UI v9.2 generates every systems schematic through first-party deterministic Python compilers and supports customized brand starters:

### 6.1 Clean-Room Open-Standards Schematic Compilers (`quiet-evidence`)
Structured topology and systems diagrams route through `skills/quiet-evidence/scripts/compilers/schematic_compiler.py` (`urn:quiet-ui:schema:v9:schematic`), covering:
- **Timed Sequence Lifelines (`sequence`)** — ITU-T Z.120 actors, lifelines, activation bars, sync/reply arrows, and timing annotations.
- **$N^2$ Interface Matrix (`n2_matrix`)** — NASA SP-2016-6105 diagonal subsystem blocks with upper/lower off-diagonal coupling callouts.
- **Fault Tree Analysis (`fault_tree`)** — NRC NUREG-0492 top event, OR/AND gates, and primary basic events.
- **Plant/Bus/Pipeline/Interlock/ER (`pid`, `bus`, `pipeline`, `interlock`, `er_lineage`) & Schedule/Matrix/Flow/Strip (`gantt`, `heatmap`, `sankey`, `strip_chart`)** — Orthogonal process instrumentation, DAG data pipelines, `2oo3` safety voting matrices, critical-path Gantt charts, WCAG-calibrated 2D heatmaps, flow-conserving Sankeys, 2D multivariate scatter clouds, and synchronized multi-track telemetry strip charts.

**Routing Strategy**: Author a structured JSON spec for the required system topology, validate conservation laws and bounds, and compile deterministic theme-bound `<svg>` output with halo labels and zero ungrounded freehand coordinates.

### 6.2 Starter Customization Kits (`personal-starter` & `brand-starter`)
The customization workspaces under `customizations/`:
- `customizations/personal-starter/` (personal portfolio / workspace theme — all 26 domain views)
- `customizations/brand-starter/` (enterprise brand palette — 22 product/engineering domain views)

**Inheritance Rule**: Starters override token values via `styles/overrides.css` while inheriting the core `@layer` hierarchy and Stage Portal machinery. In v9.7:
- Starters compile deterministically using `customizations/scripts/build_showcase.py`.
- They gain immediate access to all seven delivery mediums (`M1`–`M7`) and six data modalities (`M1`–`M6`) without modifying their `customization.json` schema.

---

## 7. Workflow WF-06 (Workflow F) — Pedagogical Scaffolding & Experimental Lab Reporting (`Educator <-> Student`)

The `Educator <-> Student / Learner` vector is distinct from both specialist-to-specialist reviews and common-reader summaries. It optimizes for **durable mental-model construction under a strict Cognitive Speed Limit** without teaching sloppy, unitless habits:

### 7.1 The Three Pedagogical Pillars
1. **Concept-Before-Symbol & One-Variable-at-a-Time Pacing**:
   - Establish qualitative cause-and-effect intuition before introducing formal algebraic symbols or dense multi-variable equations.
   - For multi-parameter models, freeze all variables except one, graph the isolated relationship, then systematically introduce secondary perturbations.
2. **Semantic Equation-to-Visual Term Binding**:
   - Utilize `quiet-ui`'s `Pedagogical Flow` chromatic budget to bind individual equation terms (`OKLCH` role accents) directly to their corresponding schematic nodes, waveform channels, and plot curves on $\ge 90\%$ neutral surfaces.
   - Example: In the optical link budget equation $P_{rx} = P_{tx} \cdot G_{tx} \cdot L_{free} \cdot G_{rx}$, each gain and loss factor shares a unique semantic color token with its physical block in the receiver schematic.
3. **Developmental `L1 -> L2 -> L3` Rigor Ramp**:
   - Progression intentionally ramps from `L1` (conceptual mental model and high-level block diagram) to `L2` (functional interface states and parameter tables) to `L3` (authentic NIST units, $1\text{--}2\text{--}5$ intervals, discrete measured runs with repeatability corridors vs. continuous theoretical curves).
   - Students are never shown ungrounded cartoon charts; authentic metrology is scaffolded with clear explanatory callouts and plain-language glossaries.

### 7.2 The Asymmetric Flow: Educator vs. Student & Field Tech -> Systems Lead

```
[Educator as Presenter] ──► Prerequisite Anchoring ──► Worked Derivations ──► Interactive Probing
                                                                                      │
                                                                                      ▼
[Student as Presenter]  ──► Headline Claim & Law   ──► Bench Dumbbell     ──► Error & Critique
[Technician Escalation] ──► Symptom & Measurements ──► Bus/Thermal Isolate──► Recovery Gantt
```

- **Educator as Presenter**: Scrubs the "curse of expertise" (unexplained leaps in derivations, ungrounded notation), enforces worked examples before problem sets, and embeds interactive parameter sliders.
- **Student as Presenter (Lab Reports & Capstones)**: Replaces chronological data dumping with formal upward structure: *Headline Claim* &rarr; *Apparatus & Controlled Variables* &rarr; *Replicated Repeatability Dumbbell with $\pm 1\sigma$ Bounds* &rarr; *Physical Error Analysis & Self-Critique*.
- **Field Technician -> Systems Engineer (TSN Escalation)**: Structures field troubleshooting from observed physical symptom, hardware isolation checklist, and bay recovery Gantt before escalation signoff.

---

## 7A. Workflow WF-07 (Workflow G) — Brownfield Retrofit, Persistent `.quiet-ui.md` & Drift Normalization

When replacing or overhauling a live production console rather than building greenfield from scratch, execute these seven migration controls so visual refinement never removes working features or drifts back into ad-hoc CSS:

1. **Load/Persist `.quiet-ui.md`, Anti-Retrofit Rule & Capability Parity Ledger**: Check the target repo root for `.quiet-ui.md` before re-asking scoping questions (`audit_quiet_html.py --init-context`), map every timeframe preset (`MTD`/`QTD`/`YTD` + Rolling `30d`/`90d`/`52w`), table, and export (`CSV`, `PNG`, `ZIP`) as `KEEP`, `CONSOLIDATE`, or `DEPRECATE`, and **never** remodel existing or end-user views into `Plot | Table | JSON` cards or inject visible `.va-connection-receipt` banners unless explicitly requested (`--backing-ui tabs`).
2. **Enforce Deprecation Blocklist**: Never render retired widgets merely because legacy keys remain on wire JSON; list retired selectors/copy under `## Deprecation Blocklist` in `.quiet-ui.md` (`[BLOCKLIST_RESURRECTION]`), pass `?include_legacy=0`, and assert DOM absence.
3. **Decompose Monolith Zooms & Keep Demo Parity Honest**: Split mixed `Overview` / `.va-scope-chip` Entity / `Item Workspace` hierarchies with an auto-closing `.va-side-rail[data-mode="overlay"]` + `.va-tree-row` drawer and stage archetypes (`.va-stage[data-stage="canvas|workbench|ops"]`), and either recompute presets on `?demo=1` fixtures or set `disabled` + explanatory `title`.
4. **Stage on a Parallel Strangler Route**: Expose the retrofit at `/v2` (or `?ui=quiet`) with `< Classic` / `New ↗` links, namespaced `localStorage` keys, and additive backend query flags so 100% of classic API/UI tests stay green.
5. **Quarantine Unlayered CSS (`layer(legacy)`) & Harden Overlays**: Wrap legacy sheets via `@import url(...) layer(legacy);` above `@layer reset, tokens, shell, archetypes, evidence, views, utilities;` and keep explicit opaque `var(--bg-surface)` on floating overlays.
6. **Guardrail 6 — Day-30 Post-Migration Drift Normalization (`Extract & Normalize`)**: Run `--context .quiet-ui.md --strict-drift` after launch stabilization to sweep `[TOKEN_BYPASS_HEX]` literals and `[INLINE_STYLE_SPRAWL]` hacks into shared `@layer shell` / view classes, retire lingering `layer(legacy)` rules, and flip `Strict Drift: true`.
7. **Guardrail 7 — Mass-Conservation Parity & Zero-Downtime Cutover**: Extract shared enums, cursors, and pluralization to the backend, assert `KPI == Sum(Sankey Col_k) == Sum(Heatmap Cells) == List total_matching` under live interactive toggles in headless CDP, adopt `QuietSankeyLayout` + bounded `QuietPeriodStepper` (`minDate`/`maxDate`, `Cal-to-Date` vs `Rolling`), and execute `/` -> `302 /v2` -> `/v1` Settings fallback -> legacy route retirement.

---

## 8. Hard Anti-Patterns & Quality Corridors

To guarantee visual calm, metrological integrity, and accessibility, every Quiet UI artifact must avoid the following operational traps:

1. **Ungrounded Bezier Splines**: Never draw smooth curves through discrete measurements. If data points are discrete, render discrete markers; if a continuous curve is shown, it must represent a calculated analytical model or calibration fit.
2. **Missing Unit Calculus**: Never display a bare number without physical units. Compound parameters must use unambiguous SI notation (`ps/km`, `nW/cm²`, `rad/s`).
3. **Table Truncation on Desktop ($\ge 1280\,\text{px}$)**: Tables must never produce horizontal scrollbars on desktop viewports. Wrap cells intelligently or split multi-attribute tables into linked panels.
4. **Saturated Cockpit Alarms**: Amber and crimson tokens (`--status-warn`, `--status-err`) must never be used for passive branding, section headers, or decorative badges. They are strictly reserved for active out-of-spec excursions.
5. **Freehand SVG Guessing**: Never ask an LLM to guess SVG coordinate numbers freehand. Author structured JSON specifications against `urn:quiet-ui:schema:v9:*` and compile through deterministic Python/JS builders.
6. **4-Variant Pill Grammar & Baseline Alignment Lock**: Never use unstyled bordered capsules or `[ BRACKETED ]` prose for status, metadata, or chart annotations. Route every badge/tag/label through the 4 strict Quiet UI variants:

| Variant | Class / API | Visual Shape & Chrome | Permitted Domain |
| :--- | :--- | :--- | :--- |
| **1. `status`** | `.va-pill[data-variant="status"]` | `18px` fixed box (`--radius-xs: 2px`). `nominal` is borderless (`transparent`, `6px` dot via CSS `::before`, Title Case `Nominal`). Excursions (`warn`/`fault`) use `10–12%` `in oklab` tint + `2.5px` start bar + `▲`/`◆`. | Live operational state (`Nominal`, `ADVISORY`, `CAUTION`, `TRIPWIRE`, `STALE DATA`, `SENSOR FAULT`). Keep `Margin +X.X%` outside the pill. |
| **2. `tag`** | `.va-pill[data-variant="tag"]` | `18px` monochrome keycap (`--radius-xs: 2px`, `--bg-elevated`, `1px solid var(--border-subtle)`). | Hardware/protocol metadata (`W1C`, `RW`, `INTERLOCK`, `Live: 0x...`, modality/rigor badges). Plain counts & `RO` render unboxed. |
| **3. `chip`** | `<button class="va-pill" data-variant="chip">` | `22px` stadium capsule (`--radius-pill: 999px`). **Round = Clickable**. | Interactive filter chips, modal triggers, clickable pedagogical equation terms (`<button>`, `<a>`, `[role="button"]`). |
| **4. `svg-knockout`** | `svg_knockout_label()` / right-gutter | Borderless canvas/enclave-matched SVG `<rect stroke="none">` + `<text>` or right-gutter `text-anchor="start"`. | Chart envelopes, diagonal slope text (`atan2`), schematic wire labels, shared waveform `DROPOUT` banners. |

   Side-by-side scalar cards MUST lock `.qe-scalar-top` (`min-block-size: 1.375rem`), title height, `.qe-scalar-val-wrap`, and `<svg class="qe-gauge-svg">` baselines within `<= 1.0px`.
7. **Rate-Epoch Comparisons, Cyclical Anti-Sum & Zero-Leak Showcases (`SHA-256[:12]`)**: Never borrow targets across pools, fabricate metrics, render `.va-kpi-gauge-track` on unbounded totals (`[FAKE_UNBOUNDED_GAUGE]`), omit `Warming up — N samples collected` when `N < 10`, compare spend across quota/tariff changes without `effective_from` rate epochs, sum cyclical hour/weekday/month patterns instead of active-day `Min–Avg–Max + Recent` whiskers (`QuietEChartsDefaults.buildCyclicalWhiskerOption`), or ship hardcoded mock JS/JSON fixtures (`[JSON_MOCK_FIXTURE]`). Sanitize public showcase snapshots via deterministic **`SHA-256[:12]`** slug aliasing and a `0`-match grep gate (`Recorded Snapshot — YYYY-MM-DD (Sanitized)`).
8. **Chrome Self-Badges, Plain Copy & Zero Emojis (`[EMOJI_IN_CHROME]`, `[JARGON_TERMINOLOGY]`)**: Never stamp `v9.x Quiet` / `Quiet UI` badges into external application chrome (`header`, `footer`, `nav`, `[role="banner"]`, `.topbar`), expose `brain:<uuid>` storage paths, use obscure jargon headings (`"Activity by Hour of Day"` over `"diurnal"`), or place Unicode pictographic emojis inside interactive buttons/tabs/toolbars—use inline `currentColor` `<svg>` icons instead.
9. **Time Binning, Wide-Script/CJK Gutters, Top Margin & Heatmap Contrast**: Bin dense time series deterministically (`QuietEChartsDefaults.binTimeSeries` -> `1h` `<= 3d`, `1d` `4–92d`, ISO `1w` `> 92d`; `[BAR_HAIRLINE_DENSITY]`), size category gutters and SVG knockout labels using East-Asian wide (`1.75x`) & zero-width combining-mark math (`visual_char_units` / `QuietSvgLayout.visualUnits` + CJK grapheme wrap, `measureCategoryGutter` with `mono` + `axisLabelMargin`; `grid.top >= 30, nameGap >= 12`; `[AXIS_LABEL_CLIPPED]` `+0.5px` top edge), align spines (`computeGridFrameGutters`, `alignPlotGridFrames`, `alignSharedAxes` engaging `independentXSpan` + distinct `yUnit`; `[PLOT_AXIS_MISALIGN]`), trim trailing future week columns (`trimTrailingFutureWeeks`) with `>= 0.06` past zero-cell contrast, use `.va-inline-bar` for `N <= 8`, and keep `[Chart + Table]` 1-column full-width while reserving 2-up `.va-plot-row` for chart-only cards.
10. **Single-Row `.va-rail-footer`, `>= 60%` Split Reader & `< 760px` `<dialog closedby="any">`**: Anchor the left-of-brand drawer trigger in `.va-shell-topbar`; consolidate `.va-rail-footer` into a horizontal `40px` `space-between` row pairing `.va-swatch-row`/`.va-swatch-btn` left with a **2-stop density toggle (`Compact | Comfortable`)** right—banning stacked footer rows, `3+` density stops, `Lock`, `< Classic`, or version pills (`[DENSITY_STOP_SPRAWL]`, `[RAIL_FOOTER_CLUTTER]`). Render rail navigation flat and borderless without `.va-card` boxes (`36px` `.va-tree-row`, `<= 1` `.va-tree-action`, `<= 5` visible children ahead of `.va-tree-more`; `[TREE_NESTED_CARD_BORDERS]`). Use `.va-split-reader-gallery` (`60–64%` prose `>= 760px`, `[PROSE_PANE_CRAMPED]` `< 55%`) + `< 760px` `<dialog class="va-modal-sheet" closedby="any">` (with global key shortcuts disabled while `dialog[open]`), `.va-period-stepper`/`.va-preset-popover` (`[TOOLBAR_CONTROL_SPRAWL]`), and `<= 88px` (`< 680px`) / `<= 64px` (`>= 680px`) sticky budgets (`[STICKY_CHROME_BLOAT]`).
11. **Canonical `@layer` Order, Overlay Opacity & `.hidden`**: Declare `@layer legacy, reset, tokens, shell, archetypes, evidence, views, utilities;` (with `legacy` optional for brownfield imports), enforce opaque `var(--bg-surface)` in terminal utility priority on overlays (`[TRANSPARENT_OVERLAY] < 0.92` alpha rejected), and keep `.hidden, [hidden]:not([hidden="until-found"]) { display: none; }` last (`[HIDDEN_LAYER]`).
12. **Page-Wide Coherence, Pill Restraint (`[PILL_SPRAWL]`), Hairline Panes & `ResizeObserver`**: Limit pages to `<= 3` repeating card structures, `<= 1` chart/half-width card, unified `.booktabs` rows, one `--chart-1..5` ramp, plain `.va-meta-inline` metadata, `.va-workbench-panes`/`.va-pane`/`.va-pane-hdr` (`40px`), and `observeChartResize(hostEl, chart)` + `min-width: 0; max-width: 100%;`.
13. **Accessible Forms, 4-Way Zero-States & 3-Tier Reversibility**: Pair every input/select/textarea with a persistent label (`[UNLABELED_FORM_CONTROL]`), trigger `:user-invalid` / `.va-field-error` on `blur`/`submit` and clear immediately on `input`, explain disabled actions with `.va-gate-reason`, give every `filtered` zero-result view a 1-click `Clear filters` button (`[DEAD_END_ZERO_STATE]`), retain cached telemetry inside `.va-stale-retained` (`opacity: 0.84`), and route soft actions through `>= 7s` pause-on-hover/focus `.va-undo-toast` rather than heavyweight confirmation dialogs.

---

## 9. Interface Lifecycle Transition & Verification Gates

```
Artifact Inception ──► [Gate 0: .quiet-ui.md & Parity] ──► [Gate 1: Schema Spec] ──► [Gate 2: Visual Review] ──► Delivery
```

| Lifecycle Phase | Active Pillar | Artifact Produced | Verification Gate Rule |
| :--- | :--- | :--- | :--- |
| **0. Intake & Scoping** | `quiet-bridge` + `quiet-ui` | `.quiet-ui.md` + Parity Ledger | `Project Mode`, `KEEP`/`CONSOLIDATE`/`DEPRECATE`, `Deprecation Blocklist`, `effective_from` epochs, `N < 10` warmup |
| **1. Shell & Medium** | `quiet-ui` | `@layer` HTML Skeleton | Single-row `.va-rail-footer`, 2-stop density, flat `.va-tree-children` (`<= 5`), labeled forms & 4-way zero-states |
| **2. Evidence Modeling**| `quiet-evidence` | Structured JSON Spec | Cyclical Whiskers (`buildCyclicalWhiskerOption`), `binTimeSeries`, on-card legend (`[ORPHAN_SERIES_LEGEND]`), `SHA-256[:12]` snapshot |
| **3. Compilation** | `quiet-evidence` | Calibrated SVG / ECharts Figures | `1–2–5` ticks, CJK-safe `measureCategoryGutter`, `grid.top >= 30`, `+0.5px` `[AXIS_LABEL_CLIPPED]`, zero `"diurnal"` jargon |
| **4. Dual-Layer Audit** | `quiet-bridge` | Review-Room / Extract & Normalize | BLUF aligned with physics proof; `--strict-drift` zero `[TOKEN_BYPASS_HEX]` / `[INLINE_STYLE_SPRAWL]`; `[BLOCKLIST_RESURRECTION]` clear |
| **5. Pre-Flight Signoff**| `audit_quiet_html.py` + `tests/` | Unified Stdlib + CDP Gates | `390/820/1440/1920px` (`[CHROME_HEIGHT_BUDGET]`, `[WORKBENCH_STAGE_TUNNEL]`, `[DUPLICATE_PRIMARY_NAV]`, `[VISIBLE_HITBOX_OUTLINE]`, `[TREE_INDENT_INVERSION]`, `[RAW_SLUG_OR_GRAMMAR_LEAK]`, `--check`) |

Run the full verification loop before shipping:

```bash
python3 -B scripts/build_all.py --check
QUIET_SKIP_CDP=1 python3 -B -m unittest discover -s tests -v
QUIET_REQUIRE_CDP=1 python3 -B -m unittest discover -s tests -v
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py quiet-ui-showcase.html --cdp --allow-showcase-chrome
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py path/to/app/web --context path/to/app/.quiet-ui.md --strict-drift
```

---

## 10. Studio Portal Navigation & Stage Interaction Contract (`v9.7.0`)

1. **Unified `<optgroup>` Domain + View Picker (`#va-view-select`)**: The Studio topbar consolidates domain and example selection inside a single `<optgroup>` selector paired with seamless cross-domain `<` and `>` stepping (`1 / 26`..`26 / 26`), resetting per-view curated form-factor and theme presets on every view switch (`<`, `>`, or picker change).
2. **Viewport-Pinned Sticky Rail & Stage-Only Scroll (`N1` / `N3`)**: On desktop (`>= 1100px`), `.va-shell-rail` is clamped to `calc(100dvh - var(--va-topbar-sticky-h, 0px))` with an internal `.va-rail-scroll` list and pinned `.va-rail-footer`. Anchor clicks use explicit stage `window.scrollTo` offset math (`spotlightAnchor`) instead of `scrollIntoView` so neither `.va-shell-topbar` nor `.va-shell-rail` ever shifts off-screen.
3. **Device Frame Presets & Full-Bleed Appliances (`Tablet` / `v08` / `v15`–`v17`)**: Portal framing supports `1080p`, `Tablet` (`1280×800` anodized bezel for `v08` interactive Plant Test & HMI Display), `Paper`, `Mobile`, and `Fill`. Optical HUD (`v15`), maritime smart-glass visor with default-on peripheral AR channel markers (`v16`), and museum-matted living-room art frame (`v17`) bleed `100%` edge-to-edge without outer white stage margins.
4. **Overview Standards Ledger (`#va-landing-standards`)**: The Studio `Overview` landing documents the 4 foundational authorities (`NIST SP 811` / `ISO 80000`, `ISA-101` / `NUREG-0700`, `FDA IEC 62366` / `NASA-STD-3001`, and `SAE J1939` / `ITU-T Z.120` / `NIST AI RMF 100-1`).

---

## 11. Workflow WF-08 (Workflow H) — Journalistic Data Articles vs. Interactive Explorers (`v9.6.0`)

Every public-data screen MUST commit 100% to **Path A** OR **Path B** — never a hybrid combining magazine essays with persistent app sidebars, slide-deck toggles, or heavy toolbars wedged above charts:
1. **Path A — Fluid Journalistic Data Article (`N0`, `v22-reading-and-mobility-brief`)**: Open on an `N0` full reading canvas (zero app rail/drawer/footer) with a single-line provenance eyebrow above the serif Question-First headline, an **inline sentence `<select>` scope dropdown** (`[data-v22-scope-select]`) driving `.va-lead-highlight`, unboxed typographic `.va-editorial-callouts`, and `.va-hex-tile.is-selected`, aligned along one shared `50rem` flush-left plumb line (`66ch` narrative paragraphs/subheads left-aligned via `margin-inline: 0`, full `50rem` `.va-breakout-wide` figures/matrices, zero code slabs). Place quiet links on the `Source:` footer line (`Source: ... · Show data table · Copy for AI`) plus a borderless top-right `Show chart` return bar (`.va-table-top-bar`) placed outside and directly above the `.va-table-wrap` frame (never inside bordered table wrappers or table headers) on expanded multi-row editorial tables.
2. **Path B — Full-Width Interactive Data Explorer (Specimens `45–49` & Workbenches `v06`, `v11`)**: Render full container width (`qe-specimen-wide`) with `.qe-svg-880` desktop minimum width scoped strictly to `@media (min-width: 900px)`, mobile cartesian `wrapAxisNames` widening `grid.left >= 80`, one unified `.va-card-actions` top bar (`[Chart | Table]`, TSV `Copy data`, `Copy for AI`, external `role="status"` confirmation), and concise `Note:`/`Source:` below. Omit redundant `Chart | Table` toggles on `<= 6`-row `paired_subgroup_bars`, avoid redundant bottom/top legends on self-labeled `dual_slopegraph`, and enable `takeaway: true` on multi-bin analytical curves (`v06`, `v11`) with ECharts refresh on return to `Chart`.
3. **Subscripts, Legend Swatches & Print Hygiene (`@media print` / `M1`)**: Render all mathematical subscripts visibly (`0.75em` baseline-offset `<sub>` in HTML, `<tspan>` in SVG, and rich `{sub|...}` in ECharts — never missing phonetic Unicode glyphs `ₐᵦᵧᵢₒ`), keep `2–4`-space waterfall X-axis labels cleanly separated (`lineHeight >= 15` / `dy >= 17`), keep column `0` (`<th scope="col">` and `<th scope="row">`) of every table left-aligned in Title Case while right-aligning `.num` columns, hide `.va-scroll-cue` on `M1`/`@media print`/non-overflowing tables, strip `.va-hex-prompt`, closed `<details>:not([open])`, `.va-table-top-bar`, and dropdown chevrons/underlines in `@media print` while unwrapping `.v9-masthead-sub` without ellipsis, and clear all editorial/print CDP gates (`[PRINT_FLOW_COLLISION]`, `[PROSE_COLUMN_STARVATION]`, `[NESTED_PROSE_SCROLL]`, `[CODE_LUMINANCE_SHOCK]`, `[DIAGONAL_TICK_OR_ROTATED_Y_TITLE]`, `[END_LABEL_CLIP]`).

---

## 12. Workflow WF-09 — Automated 4-Phase Operational Alarm Lifecycle (`ISA-18.2` / `IEC 60601-1-8`, `v9.7.0`)

Multi-panel operational consoles (`v08` Microgrid Quad, `v01` ICU Console, `v04` Cloud SRE Console, `v07` Substation SCADA, and Specimen `50`) separate calm supervision from high-salience alarm triage without alarm fatigue or layout snap:

| Phase | Trigger / Window | Visual & Focus Physics | Accessibility & Safety Contract |
| :--- | :--- | :--- | :--- |
| **1. Calm Baseline** | `0–2 s` on launch (`nominal`) | Balanced 2x2 quad or multi-panel console inside safe boundaries (`[data-alarm-phase="nominal"]`). | Zero chromatic alarm noise; nominal sibling channels stay quiet monochrome/neutral. |
| **2. Pre-Breach Approach** | `2–4 s` ramp (`approaching`) | Monitored channel trends toward limit; quiet amber `APPROACHING LIMIT` badge + signed rate of change appear. | Marks single `[data-alarm-fault-target="1"]` card warning outline; discrete transition `aria-live="polite"`. |
| **3. Autonomous Alarm Takeover** | Crossing threshold `>= 4 s` (`unack`) | Focused full-stage alert card replaces cluttered grid; shows severity pill, `00m 0Xs` elapsed clock, signed **Excursion Delta**, Full-Width Excursion Trace (28–36 samples, shaded breach area, `Threshold Crossed` pin, `-12s..LIVE` timecodes), mini timeline, sibling strip, and **`Acknowledge Alarm`** (`>= 44px`). | Opt-in pulse (`1.4 s`, `<= 2 Hz`) strictly inside `@media (prefers-reduced-motion: no-preference)`; `reduce` switches to steady high-contrast double frame; ticking timer carries `aria-live="off"`. |
| **4. Acknowledged Diagnostic** | Click `Acknowledge Alarm` (`ack`; `v07` default) | Flashing halts immediately; restores exact balanced console layout smoothly while latching steady fault highlight + **`Replay Breach`** control. | `@media print` (`M1`) always forces Phase 4 steady diagnostics (`display: none` on `.va-alarm-takeover`); timers pause on `document.hidden`; deterministic `?alarm=` hooks prevent test races. |

- **Target Channel Card Binding & Synchronized Page Status Pill**: Bind `[data-alarm-fault-target="1"]` strictly to one live telemetry card (`v08` Q2 Frequency, `v01` MAP Card 1, `v04` Latency Tile 1, `v07` Frequency Card 2) and synchronize `[data-alarm-header-pill]` + N3 topbar metrics identically (`ALL SYSTEMS NOMINAL` -> `APPROACHING LIMIT` -> `1 UNACK ALARM` -> `1 LATCHED FAULT`), paired with **Single Control Home** (`v02`, `v05`, `v07`, `v09`, `v10`, `v19`, `v20` keep chip bars inline without duplicating `Interactive Controls` in the left rail).

---

## 13. Wave 2 Studio Archetypes (`v23–v26` & Specimens `51–53`, `v9.7.0`)

1. **Semantic Config Diff Review (`v23`, Specimen `51`)**: Evaluates `r41` vs `r42` across `14` edge clusters (`6 of 24` changed, `2/14 = 14.3%` canary, `30 min` soak) with Single Control Home filters, unchanged context key toggle, responsive full-width blast chart, stacked `td[data-label]` mobile rows, and two-step rollout gate synchronizing `2 of 14 clusters` <-> `14 of 14 clusters` (`Global r42 active`) + `r41` undo toast.
2. **High-Row Telemetry Triage Desk (`v24`, Specimen `52`)**: Binds `48` events (`9` critical burst `14:20Z–14:35Z`, `14` warnings, `11` auth/TLS, `14` nominal; median `148.0 ms`) across a `24`-bucket clickable full-width histogram, live search, synchronized Right-Side Row Inspector (showing explicit zero-match notice when `0` rows match), and `Clear filters` restoration.
3. **Subsea Corridor & Link-Margin Schematic (`v25`)**: Synchronizes full-width `0–640 km` 2D bathymetry (`CLS-Alpha` to `CLS-Bravo`, `Repeaters R1–R8`, `BU-03` @ `240 km`, `Span S5` `+4.8 dB` @ `362 km`) pixel-for-pixel above the distance-locked OSNR profile (`16.4 dB` min vs `15.0 dB` SD-FEC floor) and `1.12 A` repeater table.
4. **Constrained Trade-Space Calculator (`v26`, Specimen `53`)**: Coupled sliders (`Growth 10–50%`, `Commit 20–80%`, `Runway Floor 18–36 mo`) dynamically update full-width Option A/B/C spend curves, crossover marker (`Month 14`), `10`-row ledger, amber `OVER-CONSTRAINED` warning (`OVER CEILING`) when zero options satisfy both `$5.20M` cap and runway floor, and red `None (Runway Blocked)` gate when all runway options fail.

---

## 14. Wave 3.5 Three-Layer Enforced Invariants (`audit_wave35_probes.py`)

1. **Chart & Schematic Label-to-Line Clearance (`WF-05`, `[SVG_LABEL_STROKE_COLLISION]`)**: Across `1440px`, `900px`, and `390px`, visible SVG `<text>` annotations must maintain `>= 6px` clearance from non-grid plotted polylines, slopes, and curves unless enclosed in an opaque legend/badge `<rect>`.
2. **Readable Disabled Safety Gates (`WF-01`, `[DISABLED_CONTROL_LOW_CONTRAST]`)**: Locked `:disabled` / `[aria-disabled="true"]` controls bind to `--disabled-bg`, `--disabled-fg`, and `1px dashed var(--disabled-border)` (`opacity: 1`, `>= 3.0:1` UI / `>= 2.8:1` hard CDP floor across all 4 themes, `GrayText` under `forced-colors`), guarding dark-theme active-ink rules with `:not(:disabled):not([aria-disabled="true"])`.
3. **Unbroken Monospace Parameter Keys (`WF-01`, `[PARAM_KEY_MIDWORD_WRAP]`)**: Keep `td > code` and `.w2-code` keys `white-space: nowrap; word-break: normal` above `600px` (`820–900px` tablet), allowing adjacent prose cells to wrap on word boundaries before `<= 600px` stacked cards engage.
4. **Horizontal Print Safe Margins (`WF-03` & `WF-08`, `[PRINT_EDGE_CLIP]`)**: Under `@media print`, preserve `box-sizing: border-box; padding-inline: max(1.5rem, 24px);` on `.v9-stage-inner`, `.va-editorial-article`, and `.va-question-brief` so standalone and iframe prints clear `>= 12px` edge margins.

---

## 15. Workflow WF-10 — Reusable OAW Project-Site Shell, Three-Route Hub & Social Preview (v9.8.0)

Every OAW repository portal separates plain-language discovery, optional interactive demos, and searchable documentation via one validated manifest with zero JS build tooling:

1. **Unified `46px` OAW Top Bar, Responsive Route Pill & Three-Route Hub (`/`, `/demo/`, `/docs/`)**:
   - **Left Bar (`OAW Projects` + Clean `Projects` Popover + Responsive Route Switcher)**: Far-left bold `OAW Projects` link (`hub.hub_url`) sits beside a rounded `32px` active project pill (`#oaw-projects-btn`) opening `#oaw-projects-popover` (`All Projects` Row 1 above `.oaw-pop-row-sep`, followed by spelled-out siblings `Antigravity Nexus`, `Quiet User Interface Skills` with active checkmark, and `Advanced Network Utilities`, with zero underlines). Directly to the right, `<nav class="oaw-nav-wrap">` renders `Overview`, `Demo`, and `Docs` underline tabs (`2.5px` active bar) at `>= 900px`, collapsing below `900px` into a compact `32px` `#oaw-route-btn` pill + `#oaw-route-menu` popover so `/` (`Overview`) and `/demo/` stay strictly single-bar `46px` at every viewport width.
   - **Right Bar (`Search Ctrl+K` Modal + Unified `9-Dot` Switcher + `@<owner>` Theme Menu)**: Renders three `32px` controls—(a) `#oaw-search-btn` (`Search` + `<kbd>Ctrl+K</kbd>` at `>= 960px`, `32x32` icon `< 960px`, plus `Ctrl/Cmd+K` and `/` outside `/docs/`) lazily mounting `<dialog id="oaw-search-dialog" closedby="any">` on demand (zero initial DOM/fetch, `This Space` default + `All OAW` origin-allowlisted merge, IME/arrow/light-dismiss guards); (b) `9-dot` `#oaw-pillar-btn` switcher (`Home`, `Learn` green `Open Preview`, `Projects` `Active`, and live `Research` `https://research.oaworkbench.org/` `Preview`); and (c) `@<owner>` `#oaw-user-btn` menu (collapsing label `< 680px`) holding the **4-Color Theme Switcher** (`Pure White`, `Warm Paper`, `Dark`, `Dark Paper`) syncing `oaw_theme_v99` + `quiet-ui-site-theme` (`localStorage`), `?theme=`, and `oaw:theme-change` / `oaw:studio-theme-sync` across all routes and `/demo/`.
   - **`/` (`index.html`, Overview)**: Centered `1080px` `Newsreader` editorial hero (`kicker`, `h1`, subtitle, breathing-cursor `.oaw-cmd-slug` pills, CTAs), tinted 3-step `.oaw-showcase-card` housing `.oaw-quickstart-box` copyable install commands, balanced `.oaw-pillars-grid`, domain cards, and compiled `urn:quiet-ui:schema:v9:schematic` diagrams.
   - **`/demo/` (`demo/index.html`, Optional Wrapper)**: Activated by `routes.demo.enabled` + `demo_wrapper.enabled` around `demo_wrapper.entry_path` (`studio-shell.html`); prepends the `position: static` `46px` `.oaw-topbar.va-demo-site-strip` via `render_demo_return_bar` (`Overview · Demo · Docs` kept on left, two-way `oaw:theme-change` sync) above `#va-studio-bar`.
   - **`/docs/` (`docs/index.html`, Searchable Reader & `< 960px` Chapters Sub-Bar)**: Compiles Markdown guides and fenced `urn:quiet-ui:schema:v9:*` inline `<svg>` specs (`markdown_docs.py`), embeds `#oaw-docs-search-index` (`/` focus), and adapts cleanly across widths: `>= 960px` shows the sticky `.oaw-docs-rail`, while `< 960px` (only on `/docs/`) renders a `38px` `#oaw-docs-subbar` with `#oaw-docs-toc-trigger` (`Chapters` button opening `<dialog id="oaw-docs-toc-dialog" class="va-modal-sheet" closedby="any">`) and `#oaw-docs-current-chapter` (`position: sticky` `< 680px` at `46px + 38px = 84px <= 88px` budget; `position: static` across `680..959px` within the `<= 64px` sticky cap), paired with `.va-empty-state[data-kind="filtered"]` (`#oaw-empty-clear-btn` + quick jumps).
2. **Manifest, Zero-Dep Builder, Search Index, Starter & Social Preview**:
   - **Schema & Engine**: `urn:quiet-ui:schema:v9:project-site` (`oaw-site.json`, e.g., `src/chrome/quiet-ui-site.json`) validated by `load_site_config()` (`src/site_shell/config.py`) drives the zero-dependency stdlib `src/site_shell/` package (`__init__.py`, `config.py`, `markdown_docs.py`, `search_index.py`, `social_card.py`, `builder.py`, `templates.py`, `assets/site-{shell,overview,docs,search}.{css,js}`).
   - **Deterministic Search Index (`search-index.json`)**: `search_index.py` emits static `<site_root>/search-index.json` conforming to the shared OAW `1.5.0` schema (`version`, `updated_at`, `pillar: "projects"`, `project`, `project_title`, `site_url`, `entries` covering Overview, Domain Previews, Demo, Docs sections, and `extra_entries`).
   - **MIT Starter & CLI**: Clone `customizations/project-site-starter/` (read-only baseline) and build via `python3 -B customizations/scripts/build_project_site.py --config <oaw-site.json> --out <dir>` (`--social-svg`, `--social-png`, `--bundle`).
   - **`1280x640` Social Preview**: `scripts/build_social_preview.py` writes deterministic `1280x640` SVG (stdlib) and PNG (lazy Pillow, `<= 250 KB`) cards from `social_preview` (`--check`, `--svg-only`, `--theme white|dark`).
3. **Privacy, Subpath & Hygiene Invariants**:
   - **Relative Subpath Links & Theme Persistence**: Route links use `./` and `../` subpath hrefs while `site-shell.js` carries `?theme=` across routes; pre-paint `legacy_query_keys` (`mode!=overview`, `view`, `world`, `domain`) forwards `/` directly to `demo/index.html?...`.
   - **Path Confinement, Plain Language & Strict Audit**: `load_site_config()` blocks path escapes, backslash/control-char URL obfuscation, unsafe SVGs, and private host/path/agent tokens; starter chrome omits `Quiet` self-badges, bans CSS `!important` and internal jargon, and clears `audit_quiet_html.py <dist> --strict-drift` (`--cdp` across `390px`/`820px`/`1440px`) + `build_social_preview.py --check`.

---

## 16. Workflow WF-11 — Anti-Retrofit Guardrail, Dev X-Ray & Behavioral Wiring Gates (v9.9.2)

Every analytical figure, interactive workbench, and operational form MUST bind cleanly to real backend data contracts without cluttering end-user surfaces with developer chrome.

### 16.0 Hard Anti-Retrofit Rule, Zero-Chrome Default & Format-Agnostic Dev X-Ray

- **Anti-Retrofit Rule**: AI coding agents applying or upgrading Quiet UI in an application MUST NEVER remodel existing or end-user views into `Plot | Table | JSON` cards or inject visible `.va-connection-receipt` banners unless the user explicitly asks for a multi-view developer/portal card (`--backing-ui tabs` / `backing_ui="tabs"`).
- **Zero-Chrome End-User Default (`--backing-ui none|table|tabs`)**: `compile_evidence.py` and `wrap_takeaway_card` default to `backing_ui="none"` (clean end-user visual + headless `data-producer`, `data-schema`, `data-backing-kind`, and `qe-export-payload`), with optional `--backing-ui table` for clean end-user table toggles (no raw JSON/receipts) and `--backing-ui tabs` reserved strictly for reference Studio, Component Library, and developer portals.
- **Format-Agnostic Opt-In Dev X-Ray (`?quiet_inspect=1` / `Alt+Shift+I` / Studio `X-Ray`)**: Dormant (`0px` normal layout shift) until activated via `?quiet_inspect=1`, `Alt+Shift+I` (local/preview), or the Studio `X-Ray` button (`window.QuietInspect.register(el, spec)`). Supports 5 native backing formats (`dto`, `table`, `markdown`, `form`, `solver`), displays the 4-fact Connection Receipt in the on-demand popover, and copies formatted backing cleanly via `Copy Backing`.

### 16.1 Explicit Portal Mode (`data-backing-ui="tabs"`) & 4-Fact Connection Receipt

When `--backing-ui tabs` / `backing_ui="tabs"` is explicitly enabled on a `.va-figure-card` / `.qe-figure`, it pairs visual, tabular, and JSON inspection stops (`Plot | Table | JSON` via `[data-qe-view="plot|table|json"]`) with `QuietCardExport.updateBacking(cardEl, next)` synchronization (in `none`/`table` modes, headless `data-*` + `qe-export-payload` drive Dev X-Ray without visible JSON/receipt DOM):

| Stop | Selector / Panel | Synchronization & Collapse Contract |
| :--- | :--- | :--- |
| **1. Plot** | `#<id>-chart` (active default) | SVG or ECharts canvas compiled deterministically from canonical payload; responds live to scoped controls and `QuietCardExport.updateBacking(cardEl, next)`. |
| **2. Table** | `.va-card-table-panel` (`hidden="until-found"`) | Exact `tbody tr` model matching the plotted series (`N = <count> rows` via `[data-qe-row-count]`), left-aligned row keys, right-aligned `.num` cells, and `data-qe-truncated` cap if sliced. |
| **3. JSON** | `.va-card-json-panel` (`hidden="until-found"`) | Pretty-printed `<code data-qe-json-code>` slice (`receipt`, `headers`, `rows`, `series`), 1-click `Copy JSON`, `.va-receipt-state` warmup/empty banner (`N < 10` or `N = 0`), and the 4-fact Connection Receipt. |

- **4-Fact Connection Receipt (`<dl class="va-connection-receipt" data-qe-receipt>` in `tabs`, on-demand popover in Dev X-Ray)**:
  1. **`Backend Producer`** (`data-receipt-field="producer"`): Authoritative compiler, endpoint, or module producing the payload (e.g., `compile_evidence.py`, `/api/v2/telemetry/series`).
  2. **`Schema`** (`data-receipt-field="schema"`): Explicit offline contract URI (`urn:quiet-ui:schema:v9:<modality>`).
  3. **`Wired Inputs`** (`data-receipt-field="wired_inputs"`): Comma-separated physical controls, filter chips, or query parameters that causally drive this figure.
  4. **`Freshness & Sample Count`** (`data-receipt-field="freshness_count"`): Snapshot/stream timestamp paired with `N = <sample_count>` reconciled identically against Table `tbody tr` count (`[PLOT_TABLE_JSON_MISMATCH]`).
- **Collapsed Panel Hygiene**: Inactive Table/JSON stops use `hidden="until-found"` with terminal `@layer utilities` zero-box rules (`content-visibility: hidden; block-size: 0; border: 0; padding: 0; margin: 0;`) so collapsed panels never leak a top hairline or height (`[HIDDEN_UNTIL_FOUND_BORDER_LEAK]`).

### 16.2 Schema-Bound Read-Only Form Binding & Physical Control Scoping

1. **Read-Only Telemetry & Computed Outputs (`.va-schema-form`)**: Bind live/derived parameters in `.va-schema-field` containers using explicit `<label>` + `<input readonly>` / `<textarea readonly>` / `.va-schema-output` (`font-mono`, `tabular-nums`, `--bg-subtle`) rather than mutable inputs that imply unbacked persistence.
2. **Physical Control Scoping & Non-Blocking Workbench Panes**:
   - Every filter bar, range slider, or scope `<select>` (`#v11-shock-chips`, `#v06-bin-chips`, `#v26-growth`, `[data-v24-filter]`, `[data-v22-scope-select]`, or `[data-wf11-perturb]`) MUST mutate its bound stage outputs (Plot/SVG/Canvas geometry or synchronized Table + JSON + Receipt/Dev X-Ray backing) rather than acting as decorative chrome.
   - Inside `.va-workbench-panes`, flatten nested `.va-pane .va-card` boxes (`border: 0; box-shadow: none;`, `[NESTED_WORKBENCH_CARD_BORDER]`), prevent desktop (`>= 1280px`) table horizontal overflow (`[DESKTOP_TABLE_HORIZONTAL_SCROLL]`), and render `.va-workbench-panes[data-sheet-open="true"] > .va-reflow-sheet` as an inline reflowing grid column rather than a `showModal()` dimming `::backdrop` or scrim (`[MODAL_SCRIM_BLOCKING_WORKBENCH]`).

### 16.3 Behavioral-Only Three-Pass Wiring Validator (`audit_wiring_contract.py` / `--wiring`)

`audit_wiring_contract.py` and `audit_quiet_html.py <target> --wiring` validate real handler/schema wiring, headless `qe-export-payload`, and causal responsiveness with **ZERO errors/warnings on clean `backing_ui="none"` screens**; 3-stop DOM panel checks (`[INCOMPLETE_CONNECTION_RECEIPT]`, `[PLOT_TABLE_JSON_MISMATCH]`) apply only when `data-backing-ui="tabs"` is explicitly enabled:

| Pass | Script / Mode | Checks & Failure Codes |
| :--- | :--- | :--- |
| **Pass 1: Static & Stub Scan** | `audit_wiring_contract.py` (static AST/HTML/JS) | Rejects dead `href="#"`, unwired stub handlers, unlabelled form inputs, and orphan interactive controls lacking target DOM or payload bindings. |
| **Pass 2: Schema & Headless Backing Contract** | `audit_wiring_contract.py` (`urn:quiet-ui:schema:v9:*`) | Verifies headless `qe-export-payload` JSON and schema-bound `.va-schema-form` attributes on all screens; checks 3-stop DOM & 4-fact Connection Receipts (`producer`, `schema`, `wired_inputs`, `freshness_count`, `sample_count` parity) **only** when `data-backing-ui="tabs"` is active. |
| **Pass 3: Live Chrome CDP Causal & Layout Audit** | `audit_wiring_cdp.py` (`run_wiring_cdp`, `390px`/`900px`/`1440px`) | Sweeps top-level document and `#va-stage-portal` iframe across `(1440, 900, 390)`: asserts `[HIDDEN_UNTIL_FOUND_BORDER_LEAK]`, `[DESKTOP_TABLE_HORIZONTAL_SCROLL]`, `[NESTED_WORKBENCH_CARD_BORDER]`, `[MODAL_SCRIM_BLOCKING_WORKBENCH]` (plus `[INCOMPLETE_CONNECTION_RECEIPT]`/`[PLOT_TABLE_JSON_MISMATCH]` on `data-backing-ui="tabs"`), then triggers non-default perturbations at `1440px` and `390px` on `[data-wf11-perturb]` and scoped view controls, asserting measurable Plot/SVG/Canvas OR headless/backing mutation (`[CAUSAL_PERTURBATION_NOOP]`) before cleanly resetting state. |

```bash
python3 -B skills/quiet-ui/scripts/audit_wiring_cdp.py docs/demo/index.html
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py docs/demo/index.html --wiring --cdp --allow-showcase-chrome
```

### 16.4 Security Hardening & Lifecycle Baseline (`v9.9.2`)

- **Loopback-by-Default URL Validation**: Audit URLs reject non-loopback targets unless `--allow-remote-url` is explicitly provided.
- **OS Chrome Sandbox Preserved by Default**: Headless Chromium keeps the OS sandbox enabled unless explicitly opted out via `--no-chrome-sandbox` or `QUIET_CHROME_NO_SANDBOX=1`.
- **Bounded DOM Scans & `QuietEvidence.destroy()` Teardown**: Static/CDP auditors enforce bounded DOM scan limits, and `QuietEvidence.destroy()` provides deterministic listener teardown.

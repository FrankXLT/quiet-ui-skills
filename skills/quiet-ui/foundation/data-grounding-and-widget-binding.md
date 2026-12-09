# Data Grounding & Widget Binding Contract

> **Data First, Specimen Second**: Inspect live API endpoints, SQL/JSON schemas, or `urn:quiet-ui:schema:v9:*` payloads *before* selecting any layout or component specimen. An empty or omitted sub-slot always beats an invented number.

---

## 1. Mandatory Pre-Build Workflow (Data-to-Widget Binding Map)

Agents must never start by browsing `docs/bench/evidence-bench.html`, picking an attractive card or chart, and back-filling fake numbers to make every sub-element look populated. Execute these three steps in order before writing HTML or JavaScript:

1. **Inventory Live Payloads First**: Read the actual route handlers, state stores, or dataset schemas to list every available field, its exact physical unit (`%`, `ms`, `req/min`, `USD`), its valid domain/bounds, and whether the field can be `null` or short-window.
2. **Draft a Data-to-Widget Binding Map**: Map each candidate component slot strictly to verified payload keys before rendering markup.
3. **Prune Unbound Slots**: Delete any target line, delta pill, badge, or secondary stat row whose backing field is absent or belongs to a different domain/cohort.

| UI Slot / Specimen | Verified Source Field | Physical Unit & Scale | Window / Denominator (`N`) | Absent / Short-Window Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Hero KPI Gauge (`4-up`)** | `quota.pool_used_pct` | `%` (`0–100%`) | `window_hours`, `n_requests` | Omit target pin if `daily_target_pct == null`; show warmup if `n_requests < 10` |
| **Gauge Fill Fraction** | `quota.used_tokens / quota.limit_tokens` | exact token ratio | active billing window | Render `—` for ratio if `limit_tokens` is `null` or `<= 0` |
| **Primary Trend Plot** | `series[].points[] -> {ts, val}` | SI unit from payload | `[t_min, t_max]` UTC | Omit comparison curve if baseline series is missing |
| **Operational Table Cell** | `runs[].steps` | integer count (`>= 0`) | per-run `run_id` | Render `—` for missing telemetry; never substitute `0` |
| **Alert / Envelope Line** | `policy.ceiling_steps` | matches Y axis unit | `policy.effective_date` | Draw only when all rendered runs occurred under the same policy version |

---

## 2. Sub-Slot Omission vs. Visual Symmetry

Component Library cards demonstrate maximum anatomical density—they are **not** checklists requiring every sub-element to appear in every production instance:

- **Zero Cross-Domain Target Borrowing & Unbounded Gauge Integrity (`[FAKE_UNBOUNDED_GAUGE]`)**: Never copy a policy target from one resource pool onto an unrelated metric card just to match card heights. Never render `.va-kpi-gauge-track` progress bars on unbounded cumulative totals (`steps`, `tokens`, `calls`, `events` without a real limit)—use trackless `.va-kpi-card` inside `.va-kpi-grid` instead. Whenever a bounded `.va-kpi-gauge-card` displays both a fill track and a target pin, both MUST share the exact same denominator (`0–100%` or `0–ceiling`).
- **Omit When Absent**: Inside `.va-kpi-gauge-card`, keep headline metric + horizontal fill gauge when `limit` is known, and omit optional `delta` or `target_pin` DOM nodes when absent rather than inserting `"Target: N/A"` filler lines or placeholder percentages.
- **Composite `[Chart + Table]` 1-Column Rule & Form by Category Count (`N`)**:
  - **Composite Cards Containing Both Chart & Multi-Column Table**: Render strictly **1-column full-width** across all viewports so stacked `[x_left, x_right]` pixel spines align cleanly and table cells never wrap awkwardly into 3 cramped lines. Reserve side-by-side 2-up `.va-plot-row` pairs exclusively for **compact chart-only cards**.
  - **`N <= 3` Categories -> Stat Strip or Micro-Bar (`<= 72px` tall)**: Never ship a `>= 180px` Cartesian bar chart dominated by blank space for 2–3 categories; use a stat strip or horizontal micro-bar.
  - **Zero Duplicate Time-Series Denominators & On-Card Series Legends (`[ORPHAN_SERIES_LEGEND]`)**: Never render a standalone total-volume chart next to a stacked breakdown over the same buckets; merge into **one** stacked chart with `Avg` / `P95` total reference lines, or use separate internal `yUnit` keys if intentionally separating parent vs. breakdown scales. Every multi-series chart (`>= 2` distinct series colors) MUST render a visible **on-card legend or inline `booktabs` summary `<table>`** with matching color swatches—never hide the sole legend inside a closed drawer or hover tooltip.
  - **`N <= 8` Comparison + Exact Figures -> Inline Bullet-Bar Table**: Never stack a 4–8 bar chart above a matching table; embed `.va-inline-bar` / `.va-inline-bar-fill` / `.va-inline-bar-pin` directly inside `.va-row-compact` table rows (`<= 32px`/row).
- **Reject Engineering Self-Filler & Pill Sprawl**: Do not pad operational user dashboards with internal repository or code-hygiene badges (e.g., `"64/64 <= 500L"`, git commit SHAs, file-count pills) unless the view specifically serves CI/repository auditing. Render dates, versions, counts, subtitles, hashes, and units as plain unboxed muted text (`.va-meta-inline`), use `.va-tab-strip` / `.va-tab` (`4–6px` or underline) for file/mode switchers, and reserve `.va-badge` (`--radius-sm`, max `1` per card header) strictly for semantic state exceptions (`HEALTHY`/`WARN`/`FAULT`).

---

## 3. Window Honesty, Retroactive Grading & Warmup States

Statistical clarity requires separating thin live buffers from established historical baselines and annotating rule boundaries honestly:

### 3.1 Warmup Disclosure (`N < 10` or Post-Restart Buffer)
- In-memory instrumentation resets on process restart. If a metric buffer currently contains only `"3 / 50 calls"` (or fewer than `10` samples over a sub-hour uptime window), **never** style the widget as a settled steady-state trend or long-horizon convergence metric.
- Replace trend verdicts with the explicit disclosure string **`Warming up — N samples collected`** (with observed uptime/window, e.g., `Warming up — 3 samples collected since 10:15 UTC`), and hold alert classification badges neutral (`--text-muted` / `--status-info`) until minimum sample power is reached.

### 3.2 Zero Retroactive Policy Grading & Effective-Dated Rate-Epoch Comparisons
- When a new operational guardrail or ceiling is introduced on date `T` (for example, lowering a subagent step budget to `120` steps), **never** re-score 30–90 day historical runs prior to `T` as `"violations"` against the new rule without explicit disclosure.
- **Rate-Epoch & Pricing Schedule Changes (Break-Even Comparison)**: Never compare historical usage/spend across a pricing or quota change (e.g., `ultra-5x` vs `ultra-20x`, billing tier change, or TOU tariff cutover at epoch `T_rate`) using a single constant multiplier across all dates. Store immutable effective-dated schedule epochs (`effective_from`), evaluate baseline spend under its active rate epoch, and compute post-cutover savings vs. break-even thresholds explicitly per epoch (`Recorded Snapshot — YYYY-MM-DD`).

### 3.3 Explicit Denominators, Cyclical Anti-Sum Rule & Zero-Leak Public Showcases
- **Explicit Denominators (`n = ...`)**: Every derived percentage or rate (`78.4%`, `103 tokens/s`) must carry sample size `N` (`n = 35`) or denominator context nearby so readers can tell a `3/4` post-restart spike apart from a `300/400` sustained average.
- **Cyclical Pattern Anti-Sum Rule (`QuietEChartsDefaults.buildCyclicalWhiskerOption`)**: Never sum multi-day values directly by hour-of-day (`00..23h`), day-of-week (`Mon..Sun`), or month-of-year (`Jan..Dec`). Cyclical buckets must aggregate across **active days only** (omitting zero-activity idle days from denominators when showing active load cadence) and plot **`Min–Max` range whiskers + `Active Avg` bar + `Recent Day / Week` marker** in **same physical units** (`#/h`, `kW`, `req/min`). Name titles plainly (`"Activity by Hour of Day — Min/Avg/Max Whiskers"`, never jargon `"diurnal"` -> `[JARGON_TERMINOLOGY]`).
- **Zero-Leak Real-Telemetry Public Showcases (`SHA-256[:12]`)**: Never synthesize placeholder telemetry for public GitHub Pages showcases (`?demo=1` or public build outputs) and never publish raw internal usernames, conversation IDs, local `/home/...` paths, `.lan` hosts, or IP addresses. Alias project/session slugs deterministically with truncated **`SHA-256[:12]`** digests, verify public assets via a **`0`-match privacy grep gate** over the built HTML/JS/JSON tree, and stamp the snapshot header **`Recorded Snapshot — YYYY-MM-DD (Sanitized)`**.

---

## 4. Zero Hardcoded Demo Mocks (`?demo=1` & Offline Previews)

Preview modes exist to inspect real schemas safely—not to invent flattering numbers inside frontend code:

1. **Banned Inline Mock Arrays & Static JSON Fixtures (`[INLINE_MOCK_DATA]`, `[JSON_MOCK_FIXTURE]`)**: Never hardcode multi-row synthetic JS fixtures (`const MOCK_RUNS = [...]`, `FAKE_METRICS`, `demoRows = [...]`, or literal multi-object arrays returned inside `if (isDemo)` / `demoMode`) or bundle static `.json` fixture files alongside app assets that fabricate fake document/transcript arrays.
2. **Approved Snapshot Mechanism**: When `?demo=1` is supported, fetch an explicit server-side or external anonymized runtime snapshot file carrying a top-level metadata banner: `Recorded Snapshot — YYYY-MM-DD (Sanitized)`.
3. **Honest Empty Fallback**: When no snapshot exists and no live telemetry has arrived yet, render the real empty structural shell paired with **`Warming up — 0 samples collected`** and clear instructions for ingesting live data.

---

## 5. Chrome Branding, Plain Copy & Internal Identifier Hygiene

Interfaces shipped with Quiet UI represent the **host application**, never Quiet UI's internal documentation taxonomy or agent storage layout:

- **Zero Framework Self-Badges**: Remove self-referential header badges (`Quiet UI`, `v9.x Quiet`, `Pillar 1 M3`, `Quiet-Evidence`) from live third-party application headers, nav pills, and footer bars. Label the actual product (`Nexus Ops`, `Fleet Telemetry`, `Ward Monitor`) cleanly. *(Showcase and Component Bench views inside `quiet-ui-skills` opt in explicitly during build verification.)*
- **Plain Everyday Copy & Zero Chrome Emojis (`[EMOJI_IN_CHROME]`, `[JARGON_TERMINOLOGY]`)**: Write direct headings and chart titles (`"Activity by Hour of Day"` over `"diurnal"`) and use `currentColor` inline `<svg>` icons instead of Unicode pictographs (`U+1F512` lock, sparkles, warning triangles) inside interactive controls.
- **Strip Internal Storage Prefixes**: Never expose raw agent artifact namespaces (`brain:<uuid>`, `.gemini/antigravity/brain/...`) or local workstation paths in visible tables, headers, detail drawers, or HTML templates. Map artifact references to human-readable titles or `SHA-256[:12]` aliases before rendering.

---

## 6. Zero-Chrome Backing Modes (`none | table | tabs`), Anti-Retrofit Rule & Dev X-Ray

Analytical surfaces should preserve clean end-user calm by default while still backing every figure with verified payloads and giving developers instant on-demand inspection when needed.

### 6.1 Hard Anti-Retrofit Rule & Backing Modes (`--backing-ui none|table|tabs`)
> [!IMPORTANT]
> **Anti-Retrofit Rule**: AI coding agents applying or upgrading Quiet UI in an application MUST NEVER remodel existing or end-user views into `Plot | Table | JSON` cards or inject visible `.va-connection-receipt` banners unless the user explicitly asks for a multi-view developer/portal card (`--backing-ui tabs` / `backing_ui="tabs"`).

- **Default `backing_ui="none"` (Zero-Chrome End-User Default)**: `compile_evidence.py` and `wrap_takeaway_card` default to `backing_ui="none"`, emitting a clean end-user visual paired with headless provenance (`data-producer`, `data-schema`, `data-backing-kind`, and `<script class="qe-export-payload" type="application/json">` — zero visible tab bars, JSON tabs, or `.va-connection-receipt` chrome).
- **Optional `--backing-ui table`**: Adds a clean end-user `Table` toggle (without raw JSON tabs or visible `.va-connection-receipt` banners) when end users directly benefit from inspecting tabular rows.
- **Explicit `--backing-ui tabs` (Developer / Reference Portals Only)**: Reserved for the Quiet UI Studio, Component Library (`docs/bench/evidence-bench.html`), and explicit multi-view developer portals. Attach `.va-tab-strip` (`Plot | Table | JSON`) **exclusively** to multi-point analytical figures—**never** to scalar KPI cards (`.va-kpi-card`, `.va-kpi-gauge-card`), stat strips, navigation links, or settings panels.

### 6.2 Format-Agnostic Opt-In Dev X-Ray (`?quiet_inspect=1` / `Alt+Shift+I` / Studio `X-Ray`)
- **Zero Normal Layout Shift (`0px`)**: Dev X-Ray stays completely dormant in normal end-user sessions and activates only when toggled via `?quiet_inspect=1`, `Alt+Shift+I` (local/preview), or the Studio `X-Ray` button.
- **5 Native Backing Formats (`window.QuietInspect.register(el, spec)`)**: Register figures, tables, markdown prose, schema forms, or solvers using `data-backing-kind` (`dto`, `table`, `markdown`, `form`, `solver`). When active, the on-demand X-Ray popover surfaces the **4-Fact Connection Receipt** and a one-click **`Copy Backing`** action:

| Receipt Fact | Required Content | Example Value |
| :--- | :--- | :--- |
| **1. Backend Producer** | Exact route, RPC, or Python/Go handler symbol | `GET /api/v1/telemetry/latency (telemetry.get_series)` |
| **2. Schema** | Canonical `urn:quiet-ui:schema:v9:*` or OpenAPI/Pydantic model | `urn:quiet-ui:schema:v9:latency-series` (`LatencySeriesResponse`) |
| **3. Wired Inputs** | Exact scoped DOM control IDs and active query params | `#win-range=24h, #svc-filter=auth-api` |
| **4. Freshness & Sample Count** | Last-updated UTC timestamp + sample count `N` | `2026-12-08 12:40 UTC · n = 148` (or `Warming up — 4 samples collected`) |

### 6.3 Lockstep Sync, Responsive Parity & `window.QuietCardExport.updateBacking`
- **Single-Buffer Lockstep**: `QuietCardExport.updateBacking` keeps headless `qe-export-payload` (and `Table`/`JSON`/receipt DOM when `data-backing-ui="tabs"` is explicitly enabled) synchronized from one validated payload (`KPI == Sum(Plot) == Table == JSON.rows.length`).
- **Responsive Viewport Parity (`390px` / `900px` / `1440px`)**: In `table` or `tabs` mode, keep `.va-tab-strip` inside a wrapping `.va-pane-hdr` / card footer so zero tabs clip at `390px` (`[PANE_CONTROL_CLIPPED]`), wrap tables inside `.va-table-wrap` without desktop horizontal overflow (`>= 1280px`), and render JSON inside `<pre class="va-json-view">`.
- **Empty (`N === 0`) & Warmup (`N < 10`) Handling**: When `N === 0`, route active views to `.va-empty-state[data-kind="first-run|filtered"]` (`Clear filters` CTA when filtered); when `0 < N < 10`, disclose `Warming up — N samples collected` inside the headless backing / Dev X-Ray receipt (or `.va-connection-receipt` when `tabs` is active) and omit steady-state trend badges.

```javascript
// Sync headless qe-export-payload, Dev X-Ray metadata, and optional table/tabs UI in lockstep
window.QuietCardExport.updateBacking(cardEl, {
  backing_kind: 'table', // dto | table | markdown | form | solver
  headers: ['Timestamp (UTC)', 'P50 (ms)', 'P99 (ms)'],
  rows: payload.points.map((pt) => [pt.ts, String(pt.p50_ms), String(pt.p99_ms)]),
  series: [{ id: 'p99', name: 'P99 (ms)', data_points: payload.points.map((pt) => ({ x: pt.ts, y: pt.p99_ms })) }],
  receipt: {
    producer: 'GET /api/v1/telemetry/latency',
    schema: 'urn:quiet-ui:schema:v9:latency-series',
    backing_kind: 'table',
    wired_inputs: ['window=24h', 'service=auth-api'],
    freshness: payload.from_cache ? 'Stale cache · ' + payload.updated_at_utc : 'Live · ' + payload.updated_at_utc,
    sample_count: payload.points.length, // triggers warmup notice if < 10; empty state if === 0
  },
});
```

---

## 7. Schema-Bound Form Controllers (Zero Formula Drift)

Never scatter ad-hoc JSX arithmetic (`rows.reduce(...)`) or freehand template string formatting across read-only summary tiles and drawers. Hydrate **both** read-only telemetry readouts and interactive parameter editors from one validated backend schema contract.

### 7.1 React + TypeScript Blueprint (OpenAPI / Pydantic -> Zod + React Hook Form)
1. **Generate Zero-Runtime Types**: Derive TypeScript interfaces directly from the backend OpenAPI / Pydantic JSON Schema (e.g., `openapi-typescript`) and validate boundary payloads with `zod` before rendering.
2. **Hydrate Read-Only Views via `useForm`**: Bind scalar summary panels and non-modal inspector drawers through React Hook Form `useForm({ values: validatedPayload, resolver: zodResolver(Schema) })`.
3. **Read Strictly by Typed Field Path**: Render every scalar readout through `watch(...)` / `useWatch(...)` or `<output {...register('...')}>`. When a read-only diagnostic view promotes to an interactive what-if parameter editor, field paths and validation bounds remain identical.

```tsx
import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

// Generated from backend Pydantic/OpenAPI schema: LatencySummaryResponse
const LatencySummarySchema = z.object({
  schema: z.literal('urn:quiet-ui:schema:v9:latency-series'),
  producer: z.string(),
  updated_at_utc: z.string(),
  sample_count: z.number().int().nonnegative(),
  summary: z.object({
    p50_ms: z.number().nonnegative(),
    p99_ms: z.number().nonnegative(),
    ceiling_ms: z.number().positive(),
  }),
});
type LatencySummary = z.infer<typeof LatencySummarySchema>;

export function LatencySummaryForm({ rawPayload, cardRef }: { rawPayload: unknown; cardRef: React.RefObject<HTMLElement> }) {
  const validated = LatencySummarySchema.parse(rawPayload);
  const { register, watch } = useForm<LatencySummary>({
    values: validated,
    resolver: zodResolver(LatencySummarySchema),
    mode: 'onBlur',
  });
  const sampleCount = watch('sample_count');

  useEffect(() => {
    if (cardRef.current && window.QuietCardExport) {
      window.QuietCardExport.updateBacking(cardRef.current, {
        producer: validated.producer,
        schema: validated.schema,
        sampleCount,
        updatedAtUtc: validated.updated_at_utc,
        jsonPayload: validated,
      });
    }
  }, [cardRef, validated, sampleCount]);

  return (
    <form className="va-schema-form" data-schema={validated.schema} data-producer={validated.producer}>
      <div className="va-kpi-grid">
        <div className="va-kpi-card">
          <label htmlFor="ro-p50" className="va-kicker">P50 Latency (ms)</label>
          <output id="ro-p50" className="va-nums" {...register('summary.p50_ms')}>{watch('summary.p50_ms')}</output>
        </div>
        <div className="va-kpi-card">
          <label htmlFor="ro-p99" className="va-kicker">P99 Latency (ms)</label>
          <output id="ro-p99" className="va-nums" {...register('summary.p99_ms')}>{watch('summary.p99_ms')}</output>
        </div>
      </div>
      <p className="va-meta-inline">
        {sampleCount < 10 ? `Warming up — ${sampleCount} samples collected` : `n = ${sampleCount} · Ceiling ${watch('summary.ceiling_ms')} ms`}
      </p>
    </form>
  );
}
```

### 7.2 Vanilla HTML, Python & Go Blueprint (`<form class="va-schema-form">` + `<output>`)
For server-rendered HTML, Python FastAPI/CLI outputs, or Go HTTP services without a React bundler, bind read-only scalar summaries with `<form class="va-schema-form" data-schema="..." data-producer="...">` and `<output name="..." data-field-path="...">` hydrated from one validated JSON payload matching Python Pydantic `model_dump(mode="json")` or Go `json:"..."` struct tags.

```python
# Python (Pydantic v2) & Go struct parity: exact field paths match DOM data-field-path
from pydantic import BaseModel, Field

class LatencySummary(BaseModel):
    p50_ms: float = Field(ge=0)
    p99_ms: float = Field(ge=0)
    ceiling_ms: float = Field(gt=0)

class LatencyEnvelope(BaseModel):
    schema_id: str = Field(alias="schema", default="urn:quiet-ui:schema:v9:latency-series")
    producer: str
    updated_at_utc: str
    sample_count: int = Field(ge=0)
    summary: LatencySummary
```

```html
<form class="va-schema-form"
      data-schema="urn:quiet-ui:schema:v9:latency-series"
      data-producer="GET /api/v1/telemetry/latency">
  <div class="va-kpi-grid">
    <div class="va-kpi-card">
      <label for="out-p50" class="va-kicker">P50 Latency (ms)</label>
      <output id="out-p50" name="summary.p50_ms" data-field-path="summary.p50_ms" class="va-nums">—</output>
    </div>
    <div class="va-kpi-card">
      <label for="out-p99" class="va-kicker">P99 Latency (ms)</label>
      <output id="out-p99" name="summary.p99_ms" data-field-path="summary.p99_ms" class="va-nums">—</output>
    </div>
  </div>
  <output name="sample_count" data-field-path="sample_count" class="va-meta-inline">Warming up — 0 samples collected</output>
</form>
```

```javascript
// Hydrate any .va-schema-form deterministically from one validated server/CLI JSON object
function hydrateSchemaForm(formEl, payload) {
  const resolvePath = (obj, path) =>
    path.split('.').reduce((acc, k) => (acc != null && k in acc ? acc[k] : undefined), obj);

  formEl.querySelectorAll('output[data-field-path]').forEach((outEl) => {
    const val = resolvePath(payload, outEl.dataset.fieldPath);
    if (outEl.dataset.fieldPath === 'sample_count') {
      const n = Number(val ?? 0);
      outEl.textContent = n < 10 ? `Warming up — ${n} samples collected` : `n = ${n}`;
      return;
    }
    outEl.textContent = val === null || val === undefined ? '—' : String(val);
  });
}
```

---

## 8. Physical Control Scoping

Controls must live in the exact visual container they mutate so operators never misread which plots respond to a filter or range change:

1. **Co-Location Mandate**: Every filter, dropdown, range selector, or chip strip MUST reside **INSIDE** the mutated plot/table card—or share a direct hairline `.va-pane-hdr` or `.va-side-rail` boundary with the exact pane it mutates.
2. **Ban Silent Global Topbars**: **Never** place controls in a detached global `.va-shell-topbar` when they mutate only one hidden sub-table, a single drawer tab, or silently leave adjacent charts on the same canvas un-updated.
3. **Receipt Traceability**: Every scoped control's DOM `id` and current value MUST appear in the `Wired Inputs` line of every plot's Connection Receipt that it mutates.

| Control Scope | Permitted Placement | Mandatory Receipt & Behavior Contract |
| :--- | :--- | :--- |
| **Page-Wide Invariant** (tenant, global time horizon) | `.va-shell-topbar` or `.va-side-rail` | MUST mutate **all** sibling KPIs, charts, and tables on the stage; listed in every plot's `Wired Inputs` |
| **Pane / Multi-Card Group** | Direct hairline `.va-pane-hdr` above the `.va-pane` | Controls only the cards inside that `.va-pane`; never leaks side effects to sibling panes |
| **Single-Plot Filter / Series Toggle** | Inside the card header adjacent to `Plot \| Table \| JSON` | Updates that card's `Plot`, `Table`, `JSON`, and `Wired Inputs` receipt in lockstep |

```html
<section class="va-pane" aria-labelledby="latency-pane-title">
  <header class="va-pane-hdr">
    <h2 id="latency-pane-title">Service Latency Distribution</h2>
    <div class="va-toolbar-joined">
      <label for="latency-win-select" class="va-field-label">Window</label>
      <select id="latency-win-select" class="va-select">
        <option value="24h">Last 24h</option>
        <option value="7d">Last 7d</option>
      </select>
      <div class="va-tab-strip" role="tablist" aria-label="Latency backing view">
        <button type="button" class="va-tab" role="tab" aria-selected="true">Plot</button>
        <button type="button" class="va-tab" role="tab" aria-selected="false">Table</button>
        <button type="button" class="va-tab" role="tab" aria-selected="false">JSON</button>
      </div>
    </div>
  </header>
  <div class="va-pane-body">
    <!-- Chart / Table / JSON backing container + 4-fact Connection Receipt footer -->
  </div>
</section>
```

---

## 9. Concrete Grounding Examples (Right vs. Wrong)

Compare how an agent handles partial telemetry without fabricating fields or stripping density:

### 9.1 Hero Pool Cards (Quota & Compute Monitors)
- **Wrong**: Copying a partner-pool daily allocation badge (`Target 14.28% partner/d`) onto an unlimited compute card that has no daily target, putting `.va-kpi-gauge-track` bars on cumulative unbounded tokens/steps, and adding a `Plot | Table | JSON` switcher onto a 1-number KPI tile.
- **Right**: Use `.va-kpi-gauge-card` bound strictly to `pool.used_tokens / pool.limit_tokens` and `pool.pct` (rendering the target pin *only* on cards with matching `pool.daily_target_pct != null`), use trackless `.va-kpi-card` tiles with `<output data-field-path="...">` for unbounded cumulative totals, and reserve `Plot | Table | JSON` exclusively for multi-point analytical charts.

### 9.2 Post-Restart Execution Telemetry & Historical Runs
- **Wrong**: Plotting a `3`-call post-restart memory buffer as a steady convergence chart alongside 90-day runs marked as "violations" against yesterday's `120`-step ceiling, wiring a global topbar dropdown that silently filters only a collapsed sub-table, and shipping a 6-row `demoRows = [...]` JS fixture for `?demo=1`.
- **Right**: Show **`Warming up — 3 samples collected`** (`uptime 14m`) in the Connection Receipt and `Plot | Table | JSON` backing buffer, annotate historical runs as `"Pre-policy baseline (120-step ceiling effective 2026-11-20)"` or filter violations to `ts >= policy_effective`, scope the service filter directly inside the chart's `.va-pane-hdr`, and load `?demo=1` exclusively from a timestamped server snapshot (`Recorded Snapshot — YYYY-MM-DD (Sanitized)`).

### 9.3 Clinical & Building Telemetry (Non-Software Domains)
- **Clinical SpO2 / Bedside Ward**: Bind numeric gauge to `patient.spo2_pct` (`min: 70`, `max: 100`) and ordered alarm bound `patient.spo2_low_limit` via `<output data-field-path="patient.spo2_pct">`; if arterial pH lab draw is older than `4h` or absent, render `Last lab >4h ago (—)` instead of interpolating a curve or synthesizing a normal value.
- **Solar & Microgrid Controller**: When inverter BMS drops off CAN bus (`bms_soc == null`), freeze gauge fill in neutral muted ink without false status urgency and show `Warming up — 0 samples collected` / `BMS offline`, preserving prior logged timestamp inside the Connection Receipt without carrying forward a stale `"100% Charged"` badge.

---

## 10. Interactive Spec Disclosure & Auditor Enforcement

Every specimen in `docs/bench/evidence-bench.html` exposes a compact `<details class="qe-data-contract">Data Inputs &amp; Honest Fallback</details>` contract listing required fields, optional slots to omit when null, and warmup fallback wording.

Before declaring UI work complete, run the updated portable auditor (mounts under `--mount-prefix` automatically verify existence via `[MISSING_ASSET]` and scope CSS/JS linting to subdirectory/subpath targets unless `--audit-mounted-external` is passed; use `--exclude` for vendored/legacy assets):

```bash
# Static check across mounted web assets (stdlib only, zero dependencies)
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py /path/to/dist/v9 \
  --mount-prefix /web=/path/to/dist --exclude "*.min.js"

# Live headless inspection across 390x844, 820x1080, and 1440x900
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py http://127.0.0.1:8765/web/v9?demo=1 \
  --cdp --mount-prefix /web=/path/to/web
```

The auditor enforces terminal `@layer utilities` `.hidden` placement (`[HIDDEN_LAYER]`), cumulative sticky/fixed header height (`<= 88px` `< 680px` phones, `<= 64px` `>= 680px` desktop, `[STICKY_CHROME_BLOAT]`), `<= 2px` inner plot-box axis alignment (`[PLOT_AXIS_MISALIGN]`), `[AXIS_LABEL_CLIPPED]` (`+0.5px` top edge), `[BAR_HAIRLINE_DENSITY]`, `[ORPHAN_SERIES_LEGEND]`, `[TOOLBAR_CONTROL_SPRAWL]`, `[TRANSPARENT_OVERLAY]`, `[FAKE_UNBOUNDED_GAUGE]`, `[JSON_MOCK_FIXTURE]`, `[EMOJI_IN_CHROME]`, `[JARGON_TERMINOLOGY]`, `[DENSITY_STOP_SPRAWL]`, `[RAIL_FOOTER_CLUTTER]`, `[PROSE_PANE_CRAMPED]`, `[TREE_NESTED_CARD_BORDERS]`, `[NAVBAR_SHIFT]`, `[PANE_CONTROL_CLIPPED]`, pill restraint (`[PILL_SPRAWL]`), zero chrome `Quiet` badges, zero raw `brain:` IDs, zero inline mock arrays, and zero SVG text/line collisions. (When retrofitting existing apps, also follow [`brownfield-retrofit-and-migration.md`](brownfield-retrofit-and-migration.md).)

---

## 11. Pre-Render Sign-Off Checklist

1. **Field Verification**: Have you inspected exact field names, units, and nullable keys in every endpoint backing this view?
2. **Traceability**: Does every KPI card, table column, and chart trace point directly to a documented field in your Data-to-Widget Binding Map?
3. **Sub-Slot & Track Omission**: Are absent targets omitted and unbounded totals placed in trackless `.va-kpi-card` tiles instead of fake gauges?
4. **Warmup Honesty**: Do thin buffers (`N < 10`) show **`Warming up — N samples collected`** instead of false steady-state claims?
5. **Policy & Rate-Epoch Scoping**: Are historical runs shielded from retroactive scoring and pricing comparisons evaluated per `effective_from` epoch?
6. **Cyclical & Showcase Privacy Hygiene**: Do cyclical charts plot `Min–Max` whiskers + `Active Avg` + `Recent` in consistent units (`buildCyclicalWhiskerOption`), and are public showcases sanitized via `SHA-256[:12]` + a `0`-match grep gate?
7. **Chrome & Density Purity**: Is application chrome free of `> 2` density stops (`[DENSITY_STOP_SPRAWL]`), footer clutter (`[RAIL_FOOTER_CLUTTER]`), emojis, jargon, `Quiet` badges, and `brain:` IDs?
8. **Snapshot Purity**: Are preview/demo states loaded cleanly without inline mock JS arrays or static `.json` fixture files alongside app code (`[JSON_MOCK_FIXTURE]`)?
9. **Zero-Chrome Default, Anti-Retrofit & Dev X-Ray**: Do end-user views stay free of unsolicited `Plot | Table | JSON` chrome and `.va-connection-receipt` banners (`backing_ui="none"`, or `--backing-ui table` when requested), syncing headless `qe-export-payload` / Dev X-Ray (`QuietInspect.register`) via `window.QuietCardExport.updateBacking(card, state)`—reserving `--backing-ui tabs` strictly for explicit developer/reference portals?
10. **Schema-Bound Form Hydration**: Are read-only scalar summaries and inspector drawers hydrated from one validated backend schema via React Hook Form + Zod (`watch`/`<output>`) or `<form class="va-schema-form">` + `<output data-field-path="...">` with zero freehand formula drift?
11. **Physical Control Scoping**: Does every filter, dropdown, and chip strip reside inside—or share a direct hairline `.va-pane-hdr` / `.va-side-rail` with—the exact container/plot it mutates?

> [!NOTE]
> **Conservation Over Decoration**: Whenever payload telemetry is incomplete, post-restart, or pre-policy, Quiet UI preserves interface credibility by omitting unbacked annotations, holding warmup bounds neutral, and letting empty state communicate honestly rather than synthesizing plausible-looking numbers.


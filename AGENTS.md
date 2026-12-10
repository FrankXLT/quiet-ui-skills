# AGENTS.md — Quiet UI Skills (`v9.9.2`)

Instructions for AI coding agents working in or consuming `quiet-ui-skills`. Follow the mode boundary, commands, and invariants below verbatim.

---

## 1. Mode Selection (Choose One First)

1. **Using Quiet UI Skills (Default for Application & Visualization Tasks)**:
   - Inspect target root for `.quiet-ui.md` first (`--init-context` to scaffold) and bind every view strictly from real API/schema fields via `skills/quiet-ui/foundation/data-grounding-and-widget-binding.md`.
   - **Anti-Retrofit Rule**: NEVER remodel existing or end-user views into `Plot | Table | JSON` cards or inject visible `.va-connection-receipt` banners unless the user explicitly asks for a multi-view developer/portal card (`--backing-ui tabs` / `backing_ui="tabs"`).
   - Compile quantitative evidence specs via `skills/quiet-evidence/scripts/compile_evidence.py` (defaults to `backing_ui="none"`; or `window.QuietSvgLayout`, `QuietCardExport.updateBacking`, and `window.QuietInspect.register` for dynamic browser plots).
   - Audit generated HTML/CSS/JS via `skills/quiet-ui/scripts/audit_quiet_html.py` (auto-discovers `.quiet-ui.md`; add `--strict-drift` for token bypasses/inline style drift, and `--wiring` or `audit_wiring_contract.py` for behavioral-only WF-11).
   - Brand a showcase or build a 3-route project site by cloning `customizations/brand-starter/`, `customizations/personal-starter/`, or `customizations/project-site-starter/` into `customizations/<my-site>/` (or running `python3 -B customizations/scripts/build_project_site.py --config <oaw-site.json> --out <dir>`).
   - **Treat `skills/`, `tokens/`, and all `*-starter/` directories as strictly READ-ONLY.**
2. **Contributing to Quiet UI Core**:
   - Edit source modules in `src/`, compilers in `skills/quiet-evidence/scripts/compilers/`, skill docs in `skills/`, scripts in `scripts/`, or tests in `tests/`.
   - Always regenerate all derived outputs with `python3 -B scripts/build_all.py` after editing core sources, tokens, or `llms.txt`.

---

## 2. Exact Build, Audit, Test & Preview Commands

```bash
# Install Antigravity plugin + portable skills (~/.agents/skills/{quiet-ui,quiet-evidence,quiet-bridge})
./install.sh

# Compile a deterministic evidence figure or standalone HTML5 document (defaults to --backing-ui none)
python3 -B skills/quiet-evidence/scripts/compile_evidence.py spec.json --rigor L3 --theme white --out chart.html
python3 -B skills/quiet-evidence/scripts/compile_evidence.py spec.json --backing-ui table --fragment

# Initialize .quiet-ui.md and audit external HTML/CSS/JS tree or 3-route docs/ URLs (--strict-drift / --wiring / --cdp)
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py --init-context path/to/repo/.quiet-ui.md
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py path/to/web/v9 --mount-prefix /web=/path/to/web --exclude "*.min.js" --strict-drift
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py http://127.0.0.1:8788/ --cdp --context path/to/repo/.quiet-ui.md
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py http://127.0.0.1:8788/demo/ --cdp
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py http://127.0.0.1:8788/docs/ --cdp

# Run behavioral-only WF-11 standalone 3-pass wiring validator (zero errors on clean backing_ui="none" screens)
python3 -B skills/quiet-ui/scripts/audit_wiring_contract.py path/to/web/v9 --schema schema.json --cdp
python3 -B skills/quiet-ui/scripts/audit_quiet_html.py http://127.0.0.1:8788/demo/ --wiring --cdp --allow-showcase-chrome

# Sync mirrors, rebuild skills/quiet-evidence/assets/, Studio, 3-route docs/, social preview & starters
python3 -B scripts/build_all.py
python3 -B scripts/build_all.py --check
python3 -B scripts/build_social_preview.py --check

# Run zero-dependency unit, corpora, hygiene & portability tests (skips CDP if Chrome absent)
python3 -B -m unittest discover -s tests -v

# Run full verification including all 26 Studio CDP gates + 53 Bench specimens + 3-route /docs root tests
QUIET_REQUIRE_CDP=1 python3 -B -m unittest discover -s tests -v

# Serve local 3-route preview (http://127.0.0.1:8788/, /demo/, /docs/)
python3 -B scripts/serve_showcase.py --port 8788
```

---

## 3. Repository Map

| Path | Purpose |
| :--- | :--- |
| `skills/quiet-ui/` | Pillar 1 router (`SKILL.md`), foundation (`data-grounding-and-widget-binding.md`, `public-data-and-storytelling.md`, `brownfield-retrofit-and-migration.md`, `forms-states-and-resilience.md`, `tokens-and-surfaces.md`, `typography-and-hierarchy.md`, `chromatic-purpose-budgets.md`, `navigation-morphing.md`), 7 mediums (`M1–M7`), `tokens/`, portable `scripts/audit_quiet_html.py` + `audit_editorial_print.py` + `audit_wiring_contract.py` + `audit_wiring_static.py` + `audit_wiring_cdp.py` + `audit_security_guards.py`. |
| `skills/quiet-evidence/` | Pillar 2 router (`SKILL.md`), metrology guides, deterministic compilers (incl. `compilers/civic_matrix_and_export.py`, `compilers/bitfield_compiler.py`, `compilers/math_eval.py`), and standalone `assets/quiet-evidence-bundle.{css,js}` (incl. CJK-safe `QuietSvgLayout` + `QuietEChartsDefaults` + `QuietPeriodStepper` + `QuietCardExport` + `QuietWave2Backing` + `QuietInspect` + `QuietEvidence.destroy()` / `destroyQuietEvidence()`). |
| `skills/quiet-bridge/` | Pillar 3 router (`SKILL.md`; all 3 `SKILL.md` manifests declare `license: Apache-2.0` + `compatibility:`), 7 audience lenses, 3 decision tempos, and `.quiet-ui.md`-aware Intake / Murder Board / Dual-Layer protocols. |
| `tokens/` | Canonical MIT-licensed 4-theme CSS custom properties (`white`, `paper`, `dark-paper`, `dark`, incl. `--bg-subtle`). |
| `customizations/` | MIT starter kits (`personal-starter/`, `brand-starter/`, `project-site-starter/`) and starter build/verify scripts (`build_project_site.py`, `verify_customization.py`). |
| `content/corpora/` | 6 domain corpora (`26` views, `36` JSON specs, `261` conserved metric checks) + attribution docs. |
| `src/` | First-party Studio shell (`chrome/`), `@layer` CSS (`css/00..22` incl. `20-wave2-archetypes.css`, `21-workbench-craft.css`, `22-quiet-inspect.css`), JS runtimes (`js/` incl. `studio-landing.js`, `quiet-wave2-interactions.js`, `quiet-wave2-backing.js`, `quiet-v11-solver.js`, `quiet-card-export.js`, `quiet-inspect.js`), and domain builders (`views/`). |
| `src/site_shell/` | Reusable 3-route OAW project-site builder (`__init__.py`, `config.py`), searchable markdown renderer (`markdown_docs.py`), `1280x640` social-card generator (`social_card.py`), and `assets/`. |
| `docs/` | GitHub Pages 3-route web root: `index.html` Overview, `demo/index.html` Studio, `docs/index.html` Searchable Docs, `bench/evidence-bench.html` (`53` specimens), `assets/quiet-ui-social.png` (`1280x640`), `WORKFLOWS.md` (`WF-01–WF-11`), vendored `echarts.min.js`, CC0/PD photos. |
| `scripts/` | Build & preview CLI (`build_all.py`, `build_showcase.py`, `build_evidence_bench.py`, `bench_wave2_specimens.py`, `build_social_preview.py`, `serve_showcase.py`). |
| `tests/` | Unified `unittest` suite (`test_compilers.py`, `test_corpora.py`, `test_portable_auditor.py`, `test_repo_hygiene.py`, `test_cdp_visuals.py`, `test_v970_wave2_archetypes.py`, `test_v990_wiring_and_provenance.py`). |
| `quiet-ui-showcase.html` | Standalone local 6-domain, 26-view Studio portal (live `docs/demo/index.html` wraps it with `.va-demo-site-strip`). |

---

## 4. Pillar Invocation Contracts & Schema Matrix

### Pillar 1 — `quiet-ui` (7 Delivery Mediums, Forms/Zero-States, Workbench Craft, Public Data & `N0–N4`)
- Declare **`Project Mode: Greenfield | Brownfield Retrofit`** first (`skills/quiet-ui/SKILL.md` + `foundation/brownfield-retrofit-and-migration.md`), persisting `.quiet-ui.md` (`Strict Drift`, `--mount-prefix`, `Capability Parity Ledger`, `Deprecation Blocklist`), `layer(legacy)` cascade quarantine + Guardrail 6 Day-30 Extract & Normalize (`[TOKEN_BYPASS_HEX]`, `[INLINE_STYLE_SPRAWL]`, `[BLOCKLIST_RESURRECTION]`), **Hard Anti-Retrofit Rule** (NEVER remodel existing/end-user views into `Plot | Table | JSON` cards or inject `.va-connection-receipt` banners unless explicitly requested via `--backing-ui tabs`), and **Data-to-Widget Binding Map** (`data-grounding-and-widget-binding.md`): omit absent sub-slots, render visible on-card legends for `>= 2` series (`[ORPHAN_SERIES_LEGEND]`), use trackless `.va-kpi-card` on unbounded totals (`[FAKE_UNBOUNDED_GAUGE]`), use effective-dated rate epochs + `SHA-256[:12]` showcase sanitization, show `Warming up — N samples collected` when `N < 10`, and ban mock JS/JSON fixtures (`[JSON_MOCK_FIXTURE]`), chrome emojis (`[EMOJI_IN_CHROME]`), or Quiet self-badges.
- Enforce **Accessible Forms, 4-Way Zero-States & 3-Tier Reversibility** (`foundation/forms-states-and-resilience.md` + `14-forms-and-states.css`): label all controls (`[UNLABELED_FORM_CONTROL]`), trigger `:user-invalid`/`.va-field-error` only after `blur`/`submit` and clear on `input`, explain blocked controls via `.va-gate-reason`, give every `filtered` zero-state a 1-click `Clear filters` button (`[DEAD_END_ZERO_STATE]`), retain `.va-stale-retained` cached values, and use `>= 7s` hover/focus-paused `.va-undo-toast` for soft actions.
- Enforce **Schema-Bound Form Controllers & Physical Control Scoping** (`data-grounding-and-widget-binding.md`): hydrate read-only telemetry summaries and inspector drawers from one validated payload via `<form class="va-schema-form" data-schema="..." data-producer="...">` + `<output data-field-path="...">` or React Hook Form + Zod blueprints (`useForm`/`zodResolver`/`watch`); co-locate every filter, chip strip, or slider inside—or on a direct hairline `.va-pane-hdr`/`.va-shell-rail` beside—the exact plot/pane it mutates.
- Select one medium (`M1–M7`): `M3` declares `.va-stage[data-stage="canvas|workbench|ops"]`, single-owner nav (`N4`, `[DUPLICATE_PRIMARY_NAV]`), `<= 22%` chrome height, `20px` caret + `2.25rem` tree indent, single-row `40px` `.va-rail-footer` (`Compact | Comfortable`), `>= 60%` split reader + `<dialog closedby="any">`; public data briefs (`public-data-and-storytelling.md`) pair Question-First leads, unboxed `.va-editorial-callouts`, clean zero-chrome figures (`--backing-ui none` default, `--backing-ui table` optional, `--backing-ui tabs` portal-only), calm light `<pre><code>`, `>= 35ch` prose splits, `16:9` slides, and `--cdp` print/editorial gates (`[PRINT_FLOW_COLLISION]`, `[PROSE_COLUMN_STARVATION]`, `[NESTED_PROSE_SCROLL]`, `[CODE_LUMINANCE_SHOCK]`, `[DIAGONAL_TICK_OR_ROTATED_Y_TITLE]`, `[END_LABEL_CLIP]`).
- Enforce **Workbench Craft & Page-Wide Coherence** (`21-workbench-craft.css`): render `.va-workbench-panes[data-sheet-open="true"] > .va-reflow-sheet` as an inline reflowing grid pane without `showModal()`/`::backdrop` scrims (`[MODAL_SCRIM_BLOCKING_WORKBENCH]`), flatten nested `.va-pane` card borders (`[NESTED_WORKBENCH_CARD_BORDER]`), prevent desktop (`>= 1280px`) horizontal table scroll (`[DESKTOP_TABLE_HORIZONTAL_SCROLL]`), and enforce `<= 3` repeating card structures, unified `.booktabs`, one `--chart-1..5` palette, plain `.va-meta-inline`, `<= 1` `.va-badge`/header (`[PILL_SPRAWL]`), and `<= 88px`/`<= 64px` sticky chrome (`[STICKY_CHROME_BLOAT]`, `[NAVBAR_SHIFT]`, `[PANE_CONTROL_CLIPPED]`).
- Run **Behavioral-Only WF-11 Standalone 3-Pass Wiring Validator** (`audit_wiring_contract.py` / `audit_quiet_html.py --wiring [--wiring-schema <path>] [--cdp]`): Pass 1 (`audit_wiring_static.py`) blocks dead `href="#"`, noop handlers, unlabeled inputs, and unwired controls; Pass 2 verifies `.va-schema-form` field paths and headless `qe-export-payload` JSON (3-stop DOM panel `[INCOMPLETE_CONNECTION_RECEIPT]`/`[PLOT_TABLE_JSON_MISMATCH]` checks apply only when `data-backing-ui="tabs"` is explicitly enabled, yielding ZERO errors/warnings on clean `backing_ui="none"` screens); Pass 3 (`audit_wiring_cdp.py`, `390px`/`900px`/`1440px`) blocks collapsed-panel border leaks (`[HIDDEN_UNTIL_FOUND_BORDER_LEAK]`) and noop perturbations (`[CAUSAL_PERTURBATION_NOOP]`).
- **Auditor Security Guards (`audit_security_guards.py`):** `audit_quiet_html.py` and `audit_wiring_contract.py` default to local files and loopback hosts (`--allow-remote-url` opt-in for remote targets), keep the OS Chrome sandbox enabled by default (`--no-chrome-sandbox` / `QUIET_CHROME_NO_SANDBOX=1` opt-in), and enforce 15s/10s timeouts + bounded DOM scans.

### Pillar 2 — `quiet-evidence` (Metrology, Zero-Chrome Default & Opt-In Dev X-Ray)
- Supported canonical `$schema` URNs: `urn:quiet-ui:schema:v9:scalar`, `table` (incl. `diverging_matrix`), `bitfield`, `plot` (`cartesian`, `waterfall`, `stacked_bar`, `gantt`, `heatmap`, `dumbbell`, `forest`, `sankey`, `us_hex_tile_map`, `arrow_dumbbell`, `paired_subgroup_bars`, `dual_slopegraph`), `waveform` (`strip_chart`), and `schematic` (`sequence`, `n2_matrix`, `fault_tree`, `pid_loop`, `differential_bus`, `enclave_topology`, `er_lineage`).
- Dynamic browser plots use `window.QuietSvgLayout` (`niceScale125`, `sharedNiceScale125`, `buildCanonicalTimeGrid`, `computeGridFrameGutters`, wide-script/CJK `visualUnits` + `wrapLabelLines` + `measureCategoryGutter`, `filterNonOverlappingTicks`, `placeReferenceLabel`), `QuietSankeyLayout` (`sortColumnsTopologically`, `computeActiveSlice`, `dedupeStemEmail`), `QuietTimeBinning` (`binTimeSeries` `1h`/`1d`/`1w`, `resolvePeriodBounds`, `heatmapZeroCellStyle` with `oklch`/`var(--)`), `QuietPeriodStepper` (`resolveWindowBounds`, `setPeriodMode`), and `QuietEChartsDefaults` (`buildCyclicalWhiskerOption`, `trimTrailingFutureWeeks`, `alignPlotGridFrames`/`alignSharedAxes`). Keep `N <= 3` as stat/micro-bars and `N <= 8` as `.va-inline-bar` tables.
- Compile figures with **Zero-Chrome End-User Default (`backing_ui="none"`)** via `skills/quiet-evidence/scripts/compilers/civic_matrix_and_export.py` (`build_export_payload`, `wrap_takeaway_card` -> clean visual + headless `data-producer`/`data-schema`/`data-backing-kind`/`qe-export-payload`; `--backing-ui table` for clean table toggles; `--backing-ui tabs` reserved for Studio/Component Library/developer portals), synchronized via `QuietCardExport.updateBacking` + `QuietWave2Backing` (`quiet-v11-solver.js`). Register **Format-Agnostic Dev X-Ray** (`window.QuietInspect.register(el, spec)`): dormant (`0px` normal layout shift), toggled via `?quiet_inspect=1`, `Alt+Shift+I` (local/preview), or Studio `X-Ray`, supporting 5 native backing formats (`dto`, `table`, `markdown`, `form`, `solver`) with on-demand 4-fact receipt popover + `Copy Backing`.
- Standalone usage outside this repo works cleanly via bundled `skills/quiet-evidence/assets/quiet-evidence-bundle.{css,js}` (exposing `window.QuietEvidence.destroy()` / `window.destroyQuietEvidence()` teardown and `<= 100,000`-point finite series bounds) and `skills/quiet-evidence/scripts/compile_evidence.py` (`bitfield_compiler.py` bounds `register_width_bits` to `1..128` with `<= 128` fields and optional `redact_values`; `math_eval.py` uses `compute_math_ast`).

### Pillar 3 — `quiet-bridge` (Audience Lenses, Provenance & Numerical Conservation)
- Check/persist `.quiet-ui.md` in `protocols/grill-me-audience-intake.md`, use plain everyday UI copy across headings and chart titles (e.g. `"Activity by Hour of Day"`, never jargon `"diurnal"`, `[JARGON_TERMINOLOGY]`), and preserve truth across `L1` Executive (`BLUF` + delta risk), `L2` Peer Engineering (`1–2–5` tolerances + traceability), and `L3` Operator / Patient / Learner (`<= 12` jargon terms).
- Enforce the **Numerical Conservation Law**: quantitative claims across prose, KPI scalars, and figures MUST bind to one canonical dataset, omit unbacked targets, and disclose `Warming up — N samples collected` on thin buffers.
- Enforce **Zero-Chrome Provenance & Behavioral WF-11 Signoff**: unify `.va-schema-form`/`<output>` scalar panels, headless `qe-export-payload`, and opt-in Dev X-Ray (plus `Plot | Table | JSON` when `--backing-ui tabs` is requested) behind one verified backend contract, co-locate controls to their mutated panes, and pass **WF-11** (`audit_wiring_contract.py` / `--wiring`) alongside `protocols/adversarial-murder-board.md`.

---

## 5. CSS `@layer` Cascade & Status Pill Grammar

- Preserve the canonical cascade order declared in `src/css/00-layers-and-reset.css`:
  `@layer reset, tokens, shell, archetypes, evidence, views, utilities;` (declare `evidence` before `views` so app views override component defaults cleanly, declare `utilities` last, and place `.hidden, [hidden]:not([hidden="until-found"]) { display: none; }` plus zero-box `[hidden="until-found"]` rules from `src/css/21-workbench-craft.css` inside `@layer utilities`).
- Never write `!important` in stylesheets, inline styles, or templates.
- All themes bind semantically through `[data-theme]` on `<html>`: `white` (default), `paper`, `dark-paper`, and `dark`.
- Use the 4-variant `.va-pill` grammar (`data-variant="status|tag|chip"` with `data-state="nominal|warn|fault"`, plus borderless SVG knockout halos) backed strictly by semantic tokens (`--status-ok`, `--status-warn`, `--status-danger`, `--status-err`)—never color nominal telemetry amber or crimson.

---

## 6. Hard Architectural & Negative Rules (`DO NOT`)

- **DO NOT retrofit end-user screens into `Plot | Table | JSON` cards or visible `.va-connection-receipt` banners**: Default to `backing_ui="none"` (`compile_evidence.py` / `wrap_takeaway_card`) + dormant Dev X-Ray (`?quiet_inspect=1` / `Alt+Shift+I`) unless the user explicitly asks for `--backing-ui tabs`.
- **DO NOT add required third-party runtime dependencies**: Core skills and compilers must run on pure Python stdlib (`>= 3.10`). `selenium` and `pillow` belong strictly in `[project.optional-dependencies] dev`.
- **DO NOT exceed file line budgets**: Every `.py`, `.js`, `.css`, `.md`, and `.json` source/doc file must stay **`<= 450` lines** (`SKILL.md <= 140` lines; `AGENTS.md` `115–155` lines; `docs/WORKFLOWS.md` `250–450` lines; only compiled showcases/bench/bundles are exempt).
- **DO NOT use `!important` anywhere in CSS or HTML** or violate the **`>= 11px` computed font floor** in UI controls, tables, or pills.
- **DO NOT hand-write SVG coordinates or evaluate unsafe math strings**: Author `urn:quiet-ui:schema:v9:<modality>` JSON and compile via `compile_evidence.py` (`ast`-only math evaluation via `math_eval.py` / `compute_math_ast`).
- **DO NOT connect discrete empirical data points with Bezier splines** or omit physical units / measurement tolerances.
- **DO NOT edit mirrored files independently**: Modify `tokens/quiet-ui-tokens.css`, `src/chrome/quiet-ui-site.json`, or `llms.txt` and propagate strictly via `python3 -B scripts/build_all.py` (never edit `docs/index.html`, `docs/demo/index.html`, `docs/docs/index.html`, `docs/bench/evidence-bench.html`, `docs/llms.txt`, or `skills/quiet-evidence/assets/` by hand; `llms.txt` mirrors to `docs/llms.txt` only—no `skills/quiet-ui/llms.txt`).
- **DO NOT mix license boundaries or leak private strings**: Core engine (`skills/`, `src/`, `scripts/`, `tests/`) is **Apache-2.0** (all 3 `SKILL.md` manifests declare `license: Apache-2.0` + `compatibility:`); `tokens/`, `customizations/`, and all user-generated output are **MIT** (`0` attribution obligations). Keep private IPs, internal hostnames, and personal machine paths out of committed diffs.

---

## 7. Definition of Done

Before committing or opening a pull request:
1. Run `python3 -B scripts/build_all.py` and verify `python3 -B scripts/build_all.py --check` exits `0`.
2. Verify `python3 -B -m unittest discover -s tests -v` passes (`QUIET_REQUIRE_CDP=1` for UI/CSS/SVG/compiler changes).
3. Verify `python3 -B skills/quiet-ui/scripts/audit_quiet_html.py` (with `--wiring` or `audit_wiring_contract.py` for schema-bound/interactive views) passes on any added or edited HTML/CSS artifacts.
4. Confirm `git status` contains zero temporary scratch files or unintended edits to `skills/` / `*-starter/`.

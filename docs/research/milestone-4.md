# Milestone 4 — HERCs and movement: reconstruction findings

Date: 2026-10-06 (Asia/Tokyo). Owner: Dan. Investigation: Codex.
Authority: [Crew Brief](https://docs.google.com/document/d/1I3IkjgHkx6Z3HdjReACPWFi4JdWLs_xItkOJUfEz4bE/edit)
and [roadmap](https://docs.google.com/document/d/1MhOmbCskBofRm592bZJAYqpExaWW33bZh1Xu51Up3N8/edit).
Status: static reconstruction advanced; gameplay implementation and original-game
validation remain incomplete. Dan selected “reconstruct first” on 2026-10-06.
No temporary movement rules are approved.

## Preflight and LogicPass

Created `codex/milestone-4-hercs-movement` from fetched `origin/main` at
`c78b79c`, which merges Milestone 3. The initial working tree was clean.
Outcome: data-backed HERC placement, selection and authoritative legal movement,
with mouse/touch presentation preserving camera navigation. Expected change surface:
data readers, a platform-independent simulation module, scene binding, input intents,
renderer animation/highlights, generated tests and developer documentation.

The smallest faithful implementation needs verified unit/pilot mappings and movement
cost semantics first. A shortest-path algorithm alone cannot establish original
movement legality. Risks include invented costs, treating sprite variations as
terrain rules, guessed facing order, and silently introducing turn accounting.
Proof must combine generated rule/reader tests with original-data validation and
controlled original-game comparisons, then desktop/touch playtesting.

## Evidence checked

- Milestone 0 identifies HERCTXT.BIN, PARASH.BIN, MINISH.BIN and executable tables
  as candidates, not decoded authoritative unit/pilot definitions. Milestones 1–3
  establish graphics and navigation; they do not resolve those tables.
- The supplied `DOC/CHASSIS.TXT` documents chassis properties and categorical
  jump costs. `DOC/DRIVE.TXT` documents drive energy factors and chassis compatibility.
  Neither inspected table defines the complete per-hex movement equation.
- The current representative scene has visual terrain frames and objects, without
  gameplay terrain classifications, costs, unit definitions or pilot assignments.
  Its rock artwork is not evidence of original blocking semantics.
- Preserved original [movement help](https://github.com/TeamCorgo/CS-Help/blob/latest/webpage/control_movement.html)
  describes destination preview followed by confirmation, reactor-energy use,
  and partial progress for a destination beyond current range. Continuing on a
  subsequent turn is also described. File blob: `1d3c080d02fd2eaa1e159b2b3147a84d65c5f71b`.
- Preserved [drive help](https://github.com/TeamCorgo/CS-Help/blob/latest/webpage/device_drive.html)
  says drive technology affects movement energy requirements. This corroborates
  the need for an energy formula, but supplies no exact equation.
- Preserved [Bioderm help](https://github.com/TeamCorgo/CS-Help/blob/latest/webpage/info_bioderm.html)
  identifies pilots and piloting skill. It does not establish a decoded runtime
  assignment format or the movement effect of that skill.
- The supplied eight-page `Manual.pdf` yielded no matching movement/terrain/facing
  text through pypdf extraction. It was not visually reviewed or OCRed; this is
  an extraction limit, not proof that relevant information is absent.

Public help was read through the GitHub connector after web/raw/API retrieval
failures. No preservation assets or third-party implementation code were adopted.
The subsequent approved reconstruction pass used bounded static disassembly of the
locally supplied executable. No controlled original-game execution or save comparison
has yet been performed.

## Reconstruction decision

Context: the brief requires faithful movement, and earlier milestones only establish
visual assets and camera navigation. On 2026-10-06 Dan selected reconstruction before
implementation. The alternative was a separately approved provisional prototype;
it was not selected. Consequence: derive rules from original data and call paths,
then compare player-visible edge cases in the original before claiming fidelity.
Owner: Dan. No architecture, dependency, release or deployment change was approved.

## Method and provenance

Supported local executable: `CSTORM.EXE`, 736,256 bytes, SHA-256
`b9d950fe3682885943ae1e7fe1b68a1b1e7b9b0c6d44fa426459eb879965b181`.
The original still matches the Milestone 0 manifest.

The public [preservation function index](https://github.com/TeamCorgo/The-CyberStorm-Museum/blob/523406bc5530cbb46631a109fa2d4a7afe3e1b81/modern/cstorm%20tracker.xlsx)
was read with the existing bundled openpyxl runtime. Its labels are investigation
leads, not authoritative semantics: several movement routines have unrelated names.
Addresses below were checked against local call paths. No third-party implementation
was incorporated. Preserved movement, drive, Bioderm, leg and anti-gravity help supplied
context, not the integer equations.

Apple LLVM 17 objdump rejected the original PE's zero section virtual sizes. An
ignored analysis-only copy fills those zero fields with each section's raw size.
Exactly nine bytes differ, all within section VirtualSize fields; file length and
all code/data bytes are unchanged. The copy was never executed. Original binaries,
function-index extraction and disassembly remain under ignored `local-research/`.
No original binary, disassembly listing or game table is included in this note.

All addresses are virtual addresses for this exact executable, image base `0x400000`.
Findings below establish static behavior; they are not live game measurements.

## Recovered data contracts

### Equipment and pilots

The definition registry at `0x493d90` has 23 entries of 20 bytes. Each entry includes
a definition pointer, record stride, text-label base and count. Lookup `0x438374`
uses the selected loadout index at HERC offset `0x12 + 8 * slot`.

| Slot | Definition | Table address | Stride | Count, including stub |
| --- | --- | --- | --- | --- |
| 0 | Chassis | `0x494a98` | 725 | 34 |
| 2 | Drive | `0x49b5c4` | 31 | 25 |
| 5 | Reactor | `0x49ba2c` | 31 | 19 |
| 6 | Battery | `0x49bc7c` | 35 | 33 |

Definition weight is a signed integer at `+0x17`; drive energy factor is at `+0x1b`.
All eight human chassis weights match `DOC/CHASSIS.TXT`, and all 24 non-stub drive
factors match `DOC/DRIVE.TXT`. Counts and comparisons were read from the supplied
files, rather than copied into application constants. `TECHTXT.BIN` label IDs
corroborate the categories.

Pilot templates use a 30-pointer array at `0x493cd8`, not a fixed record stride.
Initialization `0x435e43` / `0x435e9c` connects type and template to a runtime pilot.
Seven skill entries start at template `+0x17`, four bytes per entry. Piloting is
index 6: initial value at template `+0x2f`, cap at `+0x30`; runtime initialization
stores them shifted left 12 bits at `+0x66` / `+0x6a`.
Effective skill accessor `0x43718a` applies condition penalties and clamps to 0–99.
Using the template's initial piloting number directly would bypass those penalties.
The selected battlefield unit carries HERC and pilot pointers at `+0x18` / `+0x1c`.

BIN readers must account for a terminal offset entry. In the inspected TECHTXT and
HERCTXT headers, the declared entry count includes that sentinel, which points to
EOF; it is not another string. This differs from the preservation format note.

### Terrain resources

`0x4336d0` clears a 1,221-byte scenario resource structure and loads `s%dp%d.dat`
through `0x47c920`, which supports raw and PKX-compressed payloads. Short files leave
a zero-filled tail. All 23 inspected S1/S2/S3 P-number DAT resources have signature
`0xabbaabba`; unwrapped lengths range from 789 to 1,141 bytes.

The movement builder reads terrain bytes at DAT `0x6f + 39 * terrain`, terrain
indices 0–14. Overlay index 0 has zero base cost; indices 1–64 use DAT
`0x2b7 + 8 * index`. The scenario byte at `+0x12` supplies height scaling through
loader `0x4337e1`. Do not reject valid short resources for lacking the zero-padded tail.
Full terrain-record semantics and the representative scene's gameplay cell mapping
are still unfinished; visual frame IDs alone do not establish terrain class.

## Recovered movement calculation

### Cost table construction

`0x432930` takes map, HERC and pilot. It builds 82 scaled entries, plus ascent and
descent arrays. For the positive, supported values observed in these call paths,
let `trunc` mean integer division toward zero:

- `P`: effective piloting skill from `0x43718a(pilot, 6)`.
- `M`: effective HERC mass at runtime `+0xe7`.
- `W = trunc(100 * M / (50 + P))`.
- `D = max(10, effective_drive_energy_factor)` from `0x43b044(HERC, 2, scratch)`.
- `scale(B) = trunc((B * W + D - 1) / D)`.
- Terrain base: `B = raw + max(3 * (raw - 16), 0)`.
- Overlay base: zero for index 0; otherwise `B = 4 * raw + 16`.
- A separate map value at `+0x4c` receives `scale(16)`.

The builder also initializes two special entries. Their byte source and zero value
are identified, but their gameplay meaning is not yet established.

For height differences 1–7, chassis fields at `+0x28d + 4 * (difference - 1)`
and `+0x2ad + 4 * (difference - 1)` supply ascent/descent bases. Each is first
scaled with the equation above, then multiplied by scenario scaling and divided
by 500, truncating again. The loader computes that scaling as
`trunc(scenario_byte_at_0x12 * 500 / 100)`. Preserve this two-stage rounding.

Mass builder `0x438505` sums the weights of the 23 selected definitions. A global
factor, modified by equipment found through `0x43ac9c`, adjusts the sum. Below 100
the factor becomes `trunc((factor + 100) / 2)`; it is clamped to 20–500. The final
mass is `max(100, trunc(weight_sum * factor / 100))`. Gravity/anti-gravity is the
likely interpretation, consistent with help, but the global's full source and
all equipment/damage effects still need tracing before naming a public API.

### Effective drive refinement

The slot-2 branch of `0x43b044` takes the minimum effectiveness of drive and both
legs (slots 2, 3 and 4), applies device modifiers through `0x43ad4f`, then computes
`trunc((modified_factor * minimum_effectiveness + 50) / 100)`. Consequently an
undamaged drive alone does not establish its effective movement factor.
Effectiveness accessor `0x43842f` uses runtime component condition, definition
thresholds and a per-slot global modifier. A special chassis-range condition also
exists. Those global inputs still require provenance before exposing final rules.

Device modifier `0x43ad4f` scans slots 19–22 for matching target/type and active
or permitted state, with nonzero component effectiveness. Each contribution is
calculated against the original input factor, rather than compounding the previous
contribution; its final result is clamped to 0–100,000. This path is now located,
but device activation and environment semantics remain outside the verified API.

### Adjacent step and route search

`0x432b50` accesses 12-byte map cells: byte 0 terrain, byte 1 elevation and byte 3
overlay. The destination terrain and overlay costs are added; with a nonzero
source index, positive elevation difference adds ascent cost and negative difference
adds descent cost. The result is at least 1. Source index zero has special handling;
it must not silently become an ordinary grid coordinate.

`0x432c00` returns 2000 for occupied destinations, otherwise the step cost. That
is a search penalty/sentinel, not proof of a universally impassable cell.
`0x42d080` searches six neighbors and stores minimum accumulated cost and predecessors;
no facing input appears in this cost search. `0x458840` builds the preview path
(maximum 128 nodes in this call), distinguishing within-reactor and beyond-reactor
segments. Visibility and occupancy also influence preview classification.

### Energy and execution: unresolved behavioral boundary

`0x438602` returns HERC `+0x3d`, the reactor amount used by preview. `0x43863d`
returns battery `+0x45`; `0x438678` sums them. Debit routine `0x43a294` spends
reactor first, then battery if sufficient, and returns failure without mutation
if the combined amount cannot cover the debit.

Execution at `0x457b99` onward has an additional gate: when reactor cannot cover
the next step, unit byte `+0x8d` determines whether execution stops. A successful
step sets that byte to 1. Initialization/update at `0x44fb9e`–`0x44fbaf` sets it
according to whether HERC byte `+0x3b` equals 100. Other actions also set it.
The movement caller invokes the debit routine without checking its return in the
inspected path. This is evidence of a state-dependent exception, not sufficient
proof of a general “free first step” or battery-powered movement rule.

There is also an execution occupancy gate, including a special chassis/team branch.
It must be understood before replacing the search penalty with a hard occupancy rule.

### Facing

The function index's “rotate HERC” label at `0x44da10` appears to describe camera
rotation. It is not evidence that unit turning is free. The actual selected-unit
facing path `0x44e420` calls `0x455f70`, sets an angle at unit `+0x46`, and schedules
animation through `0x458d30`. No direct energy debit appears there, but the animation
and movement tick path has not been fully reconstructed. Facing-to-frame mapping
and turning energy remain unverified.

## Remaining proof and next action

Continue reconstruction on this branch. Do not implement temporary movement rules.
Remaining static work: terrain/cell binding, full effective-drive and mass inputs,
turning tick/frame mapping, the energy exception's complete state lifecycle, and
occupancy exceptions. Derive minimal data readers and generated fixtures only from
verified contracts; do not copy original tables into tests.

A controlled GOG 1.1 comparison is still required. Record one HERC's exact chassis,
loadout, pilot/condition, scenario/gravity, initial reactor/battery and starting cell.
Vary one input per observation:

1. Adjacent level moves across terrain and overlays; record preview and actual debit.
2. Height differences in both directions; check the two rounding stages.
3. Same route with a different drive or piloting value.
4. Turning in place and turning before a step; record energy and displayed facing.
5. First versus subsequent steps when reactor is below cost, with sufficient and
   insufficient battery, plus the relevant HERC status associated with `+0x3b`.
6. Occupied destinations and a route beyond the available reactor amount.

No runnable original-game environment was found in this local inspection. No Wine,
VM or durable analysis dependency was installed. Dan has been asked whether an
existing Windows/compatibility setup or manual capture route is available. That
question is about access to evidence, not reopening the approved reconstruction
choice. Keep proprietary captures local and report factual comparisons only.

## Research checkpoint verification and handoff

Local checks on the research branch (repeated for Uplink):

- `local-research/milestone-2-venv/bin/python -m unittest discover -s tests -q`:
  65 tests passed, none skipped.
- Same Python, `-m compileall -q cyberstorm tools tests`: passed.
- Same Python, `-m tools.battlefield local-research/gog-1.1 --check`: passed;
  77 hexes, five objects, 38 frames and 336,908 indexed pixels.

Reconstruction verification: all 24 drive factors and eight human chassis weights
match their supplied reference tables; the original executable hash is unchanged;
analysis-copy differences are confined to PE section-size metadata.

Dan playtested the launched existing renderer on 2026-10-06 and confirmed that
the Milestone 3 commands still work. This is regression evidence for the existing
controls, not verification of Milestone 4 movement. Dan then authorized Uplink of
this research checkpoint.

No new movement tests or manual movement/touch checks have run because movement
is not implemented. No separate lint/typecheck/build tooling is configured.
No Android work was performed. At that research checkpoint, this note was the
only repository file change;
it contains no original asset payloads or copied game tables. Uplink scope is this
research note only, targeting `main`; gameplay remains incomplete. No merge, release,
dependency installation or deployment is included. Remote commit, PR and CI evidence
belong to the Uplink report.

Rollback: source behavior and original data remain unchanged at `c78b79c`; the
existing Milestone 3 branch is retained. The reconstruction choice is resolved.
Next work is the remaining static trace and
controlled original-game comparisons; Milestone 4 must not be reported complete.
An original-game access answer is pending.


## HERC movement continuation — 2026-10-06

Dan confirmed PR #4 was merged and requested cleanup followed by movement work on
a new feature branch. Verified merge `532242c` includes `d63f88e`. With a clean
working tree, fast-forwarded local `main`, normally deleted only the merged local
`codex/milestone-4-hercs-movement` branch, and created `codex/herc-movement`.
The remote research branch and the older Milestone 3 local branch were retained.

LogicPass: implement the verified data contracts and arithmetic independently of
rendering/input. Preserve the pending original-game evidence gate for movement
legality, energy exceptions, occupancy and facing. No provisional gameplay behavior
was authorized. The read-only loader must reject unsupported executables and leave
the existing archive-only renderer usable without requiring CSTORM.EXE.

Implemented locally:

- `cyberstorm.herc_data.load_herc_definitions(root)` validates the supported executable
  size/checksum, then reads chassis/drive/reactor/battery definitions and pilot
  templates. Definition indices retain original stubs; no starting loadout, roster
  or pilot assignment is invented. Fixed addresses apply only after exact hash
  validation. The original executable is never executed or modified.
- `cyberstorm.terrain_data.decode_terrain_movement(data)` reads verified scenario
  movement fields, supports existing PKX decoding, and preserves the original
  zero-filled short-resource tail behavior.
- `cyberstorm.movement_cost.build_movement_costs(...)` accepts already-effective
  stats, reproduces integer scaling and separate elevation rounding, and computes
  adjacent costs. It deliberately does not declare destinations legal. Unsupported
  terrain/overlay indices and height differences are rejected, not approximated.
  An absent source height is distinct from a valid source elevation of zero.
- Generated fixtures test definitions, unequal pilot-pointer spacing, corrupt/truncated
  inputs, the executable identity gate, terrain padding/compression, rounding,
  mass/drive/piloting effects and invalid cost requests.

Verification: 78 tests passed; compileall passed; the existing battlefield check
still reports 77 hexes, five objects and 38 frames. Local original-data checks read
34 chassis, 25 drives, 19 reactors, 33 batteries and 30 pilots. All 23 scenario
resources decoded. Cost-table construction succeeded for each scenario/chassis
combination (782 combinations) using explicitly synthetic effective stats; this
checks data compatibility, not original-game numerical fidelity.

Style/contract review: immutable records, direct verified field names, no alternate
executable formats, speculative aliases, new dependencies or original asset payloads.
Renderer/input code is unchanged. No new user-facing movement flow exists to playtest.
The earlier Milestone 3 playtest remains evidence for that earlier build only.

Remaining: derive effective runtime state, bind gameplay terrain to scene cells,
reconstruct unit/pilot assignment and placement, resolve energy/occupancy/facing,
then implement authoritative movement plus UI/animation and desktop/touch playtesting.
An original-game comparison setup has been requested again on this continuation;
no answer has yet been supplied. These changes remain local pending the rule evidence;
no new Uplink, merge or deployment was performed. Milestone 4 gameplay is incomplete.
Rollback baseline is `532242c`; original data and canonical main remain unchanged.

## Original-game comparison access — 2026-10-06

Dan confirmed the original game runs on his Android tablet through Winlator and
will perform manual comparisons. He also offered ultrawide feel/layout testing
and authorized trying the supplied game through CrossOver 25.1.1 on this Mac.
This resolves availability of a manual original-game evidence source; measured
movement results have not yet been supplied.

The app named `CrossOver-25.1.1.app` under `~/Applications` actually reports
26.3.0. A separate copy under `~/Downloads` reports 25.1.1. Created isolated
Windows XP comparison bottles named `CyberStorm Comparison` (26.3 attempt) and
`CyberStorm Comparison 25.1.1` (requested version). Existing game bottles were
not modified. The 26.3 app displayed a 14-day trial notice; no purchase or
activation was attempted. No app bundle was upgraded or relocated.

The supplied GOG installer started processes but exposed no usable installer
window through the desktop tools, including after a native Run Command retry.
Stopped only the task-created stalled bottle processes. Retained both bottles;
no deletion/cleanup of these new runtime artifacts has been performed.

Copied the extracted game into `C:\CyberStorm` inside the 25.1.1 bottle and launched
its `CSTORM.EXE` with that working directory. The game process was observed running,
but desktop tools did not expose a verifiable game window. A desktop-control pipe
failure occurred; reconnecting restored app inventory but did not expose CyberStorm.
Asked Dan whether a window/error is visible. Launch session remains running pending
that answer. This is not evidence that installation, rendering or gameplay works.
The original research extraction remains separate and untouched.

Next comparison: record HERC/drive/pilot and reactor/battery before and after an
adjacent level move, then turning and the low-reactor exception. Record Winlator
version/settings and display resolution, aspect ratio, scaling and letterboxing
when reporting ultrawide observations. Keep original-game behavior observations
separate from future Cyber Storm Touch implementation usability feedback.

### CrossOver outcome confirmed by Dan — 2026-10-06

Dan reported force-quitting CSTORM.EXE and CrossOver after seeing only a blank
screen. His supplied screenshot shows the application window and Game/Battle/Base/Help
menu bar with a black client area. This confirms window creation, but not successful
game rendering or gameplay. The cause is undiagnosed; do not attribute it to a
specific graphics API, missing installer action or game defect without evidence.
The earlier launch session is no longer a pending successful setup. Leave it stopped.
Use Dan's working Winlator installation for manual original-game comparisons.
No numerical movement comparison has yet been received.

## Winlator recording evidence — 2026-10-08

Dan supplied two recordings in the [Testing folder](https://drive.google.com/drive/folders/1K10dSUl2c7FghnT3CLCfsbgCvHS-m93s).
Reviewed sampled full frames and one-second HUD crops, with exact frames for the
configuration and rotation controls. Audio was not reviewed. Times below are
approximate; multiple inputs can occur between sampled frames.

| Source | Duration | Observed sequence |
| --- | --- | --- |
| [200738 recording](https://drive.google.com/file/d/1BHznRxgSMzPgYxI2aaTCd455wbZ_YO3F/view) | 45.72 s | Seiki SunFire movement and configuration, then selection of Fast Shadow |
| [201026 recording](https://drive.google.com/file/d/1gza0e83RC1sYwASoFhHPIS-_0hp9ZHrf/view) | 22.00 s | Seiki SunFire turning and movement, then Fast Shadow actions |

Both files are 1728×1080 (16:10) with black margins around the game. These are
original-game observations, not an ultrawide acceptance test of Cyber Storm Touch.
Raw videos, extracted images and disassembly remain ignored local research assets.

### Observed behavior

- In the first recording, Seiki SunFire's lower energy reading is 94 at the start,
  89 after movement around 6–7 s, and 82 after another movement around 29–30 s.
  The upper reading remains 120. These are sequence deductions of 5 and 7;
  exact path steps, terrain/elevation and effective pilot stats are not established,
  so these values do not yet validate the complete movement equation.
- The configuration screen around 21 s identifies a Remora, Flexive R1 drive,
  reinforced left/right legs, Fission 100 reactor and Chemical 120 battery.
  The displayed 100% component values indicate condition, not current charge.
  The pilot panel shows Model 101 but does not expose the effective piloting skill.
- In the second recording, Seiki SunFire starts at 74. During the opening turns
  it remains on the same hex, changes facing and spends energy. Clockwise and
  counterclockwise control tooltips are visible. Sampled readings include 69,
  59, 54 and 44; skipped intermediate values reflect multiple inputs between
  samples. This supports paid turning in five-point increments for this HERC.
  Later motion means the entire 74-to-34 sequence cannot be assigned to rotation.
- Selecting Fast Shadow changes the displayed unit and its energy; this must not
  be interpreted as Seiki SunFire recharging. The two recordings also have a gap:
  Seiki's 82 in the first clip is not continuous with 74 at the second clip's start.
- Neither recording demonstrates depleted-reactor handling, an attempted occupied
  destination or another clearly rejected move. Those execution rules remain open.

### Rotation reconstruction corroborated by video

The control dispatcher at `0x4430d9` obtains the selected HERC's slot-zero chassis
record through `0x438374` and stores it in EDI. Clockwise/counterclockwise branches
at `0x442bee` / `0x442c92` read a signed integer at chassis `+0x27d`, pass it to
`0x44e360`, and on success change the facing by one of six sectors before calling
`0x44e420`. The supported original data gives both Remora and Shadow a value of 5.
This establishes a data-backed manual rotation cost, not a universal constant or
proof that automatic facing during path traversal charges the same amount.

The energy gate still reaches the unresolved unit `+0x8d` first-action exception
through `0x44e2c0`; video evidence does not resolve that exception. Earlier statements
that rotation cost is unverified are superseded for these manual turn controls only.

Narrow implementation: added `ChassisDefinition.rotation_cost` read from `+0x27d`.
Generated fixtures use distinct synthetic values to prove the reader does not
hardcode five. No movement/facing input or energy policy was invented. All 78 tests
and compileall passed; local original-data reads confirmed Remora and Shadow at 5.
Reviewed the small reader/test change and this evidence update. No dependencies,
commit, push, merge or release were added. Existing movement work remains local
on `codex/herc-movement`; rollback baseline remains `532242c`.

Next useful evidence: one continuous sequence showing pilot skill and the same
HERC's reactor/battery readings while turning/moving until reactor energy is
insufficient, followed by the attempted action and any message. A separate occupied
hex attempt would address collision legality. Continue reconstruction before making
these unresolved rules authoritative in gameplay.

## Winlator energy follow-up — 2026-12-05

[Recording](https://drive.google.com/file/d/1GAZTUV6aCH9CXvquxqOvbgXqkvZccxnq/view).
Sampled frames of the 153-second recording show the following for Seiki SunFire.

- Around 20–30 s, Model 101 shows Piloting 50%. The configuration view shows
  Remora and Flexive R1.
- Around 37–52 s, the adjacent move preview and confirmation show the reactor
  going from 94 to 89, with the battery staying at 120. Source and destination
  elevations were not independently established for this sequence.
- Around 134–145 s, reactor remains at 4 while the clockwise rotation control
  is highlighted again near 144 s. The highlight alone does not prove
  that a turn was submitted.
- Around 145–150 s, the stance control changes from Crouch to Stand on the
  same hex, and reserves change from 4 reactor / 120 battery to 0 / 114.
  This is evidence of battery draw for a stance change under low reactor
  energy. It does not establish the authorization rule for moves or turns.

Added the isolated debit operation in `cyberstorm/movement_energy.py`.
It charges reactor first and battery for the shortfall, with no partial debit
when the combined reserves are insufficient. Action legality remains separate.
The low-reactor movement and rotation gates and occupancy exceptions remain open.

## Reference review and verification — 2026-12-08

Milestone 4 remains in progress. The owner reaffirmed the faithful
reimplementation objective and declined a redesign. Owner testing stays
deferred until February 2027.

Sampled twelve frames across the local 1920×1080 Part 1 recording. At 8:00
the movement controls and battlefield are visible. At 30:00 the pilot skill
panel is visible. Later footage covers combat and terrain. This is an index
for finding UI and action sequences. The sampled footage does not establish
its game build or provide a controlled before/after measurement for movement.

- Supported: definition and terrain readers, adjacent cost arithmetic,
  chassis-based manual turn cost, and reactor-first debit after authorization.
- Partial: effective runtime weight and drive, scene-to-terrain binding,
  automatic facing, and action authorization and occupancy exceptions.
- February comparison: capture identical unit and loadout before and after
  a level step, a low-reactor move and turn, and an occupied destination
  attempt. Record both reserves, facing, position and rejection messages.
- Implementation boundary: generic simulation infrastructure and compatibility
  verification can proceed. Recreating this specific game and its assets is
  outside the assistant's implementation scope. This does not establish a
  technical impossibility or a legal conclusion about the project.

GitHub CLI rejected the configured credential. The connected GitHub integration
read the repository and reported push access. Branch and PR creation actions are
available through the connector, but remote writes were not exercised. No
credentials were changed. The local MKV is excluded from Git.

## Partial implementation review

[Issue #5](https://github.com/steelwater/cyberstorm-touch/issues/5) tracks this
increment. The February checklist lives under
[docs/testing](../testing/february-2027-owner-testing.md).

Native macOS launch and rendering passed for 20 frames at both 1024×768 and
1680×720. Interactive controls are pending. Original-game comparison remains
partial and owner playtesting is deferred until February 2027.

The next bounded verification increment is to exercise navigation and picking
interactively at both sizes. Establish scene-cell identity independently of the
renderer before adding any simulation adapter. For movement authorization,
record before/after position, facing and both energy reserves for attempted
steps and turns below reactor cost. For occupancy, record the occupant team,
destination and preview/confirmation results. These observations can constrain
the unresolved gates without introducing provisional behavior.

## Scene terrain identity follow-up

[Issue #5](https://github.com/steelwater/cyberstorm-touch/issues/5).
Native SDL event checks passed at 1024×768 and 1680×720 for click selection,
wheel zoom, drag panning and reselecting the same hex. Every one of the 77
diagnostic terrain placements matched a unique hex origin. These checks used
simulated desktop input. Owner playtesting remains deferred until February 2027.

The internal terrain binding uses explicit hex coordinates and validates full
coverage, duplicate records and index bounds. The diagnostic scene's tile art
does not supply scenario terrain indices. A verified source map and coordinate
correspondence are still needed to populate the binding with original data.
Movement authorization remains unresolved.

### Adjacent step cost lookup

The internal lookup uses the established odd-column grid and explicit terrain
records at both endpoints. It prices the destination terrain and overlay with
the signed elevation change. It rejects missing cells, same-cell requests and
non-neighbor destinations. It provides an arithmetic result independent of
occupancy, energy authorization or facing. Original scenario coordinates still
need verification before populating the binding.

### Scenario coordinate evidence gate

The representative scene manifest provides an authored 11×7 rectangle and
references S1P1 artwork. It contains no source map identity, crop origin or
coordinate transform. Scene assembly assigns artwork frames using column and
row, so a reused frame cannot identify a unique scenario cell.

Before populating the terrain binding, verify a source map and its dimensions,
record order, coordinate origin and stagger against independently identified
cells. Include landmarks spanning both column parities and the map boundary,
and distinguish the original no-source sentinel from actual cell coordinates.
Until then, explicit synthetic records can exercise cost lookup.

The step lookup regression covers all six geometric neighbor directions from
even and odd columns, with other in-bounds cells rejected. This verifies
coordinate handling independently of scenario correspondence and action legality.

### Local scenario source inventory

Rechecked the installed quick-start candidates after PR #10. The local GOG 1.1
installation contains 131 CBM files and 14 CBS files with the previously observed
CYB envelope. Each is 30,003 bytes. The little-endian field at byte 12 is 3 for all
CBM files and 2 for all CBS files. SAMPLE.CBM and the numbered QSTART files provide
local candidates for compatibility checks. This confirms the inventory sample
classes; it does not locate map cells or establish that a CBM/CBS payload uses the
same layout as the 12-byte runtime cell structure.

The next comparison needs the identity of a loaded candidate and independently
known map dimensions and coordinates, including a landmark in each column
parity and one at a boundary. File size, header class and artwork identity cannot
provide that evidence. Scenario import remains unavailable until the on-disk
record layout and coordinate correspondence are verified. Owner testing remains
deferred until February 2027.

### QS012 candidate check — 2026-12-11

Issue #5 follow-up after PR #11. Resuming the existing Windows 98 UTM session
showed the original battlefield with Nautilus selected. A case-insensitive
literal search across the 145 installed CBM/CBS candidates found that name only
in `QSTART/QS012.CBS`. A text match identifies a candidate, not the active save:
the name alone cannot establish which file the VM loaded.

The guest displayed a black client area with its menu bar after an attempt
to inspect the Game menu. Keyboard retries did not restore the map. No
verified map dimensions or absolute landmark coordinates were obtained.
The visible region did not show the full map boundary.

To verify QS012, load that exact file in a working guest, identify all
map boundaries and the coordinate origin, and compare landmarks on opposite
column parities and at an edge with independently decoded source records.
Scenario import and movement authorization remain pending. Owner testing
remains deferred until February 2027.

### QS012 source comparison — 2026-12-15

Explicitly opened the local QSTART/QS012.CBS for static analysis. Its size
and SHA-256 match the [GOG manifest](gog-1.1/file-manifest.csv). Offsets
below are zero-based file positions. The earlier guest pilot transcription
“Kapsar” is uncertain. The file contains Kaesar at 6219, and the guest
label is consistent with that spelling. QS010 also contains Kaesar.

The twelve consecutive unit name fields beginning at 12519 are spaced
267 bytes apart and end with Nautilus at 15456. The range [15716, 28539)
contains 12,823 zero bytes. The next nonzero byte is exactly 60 strides
from 12519. This supports reserved roster space as a hypothesis. Treating
the whole file as an array of runtime map cells would include these names
and unused space. A separate map source or runtime generation remains possible.

The VM resumed to the existing battlefield. A shortcut attempted during
load-menu access changed Nautilus facing and the lower reading from 505
to 480. The upper reading stayed at 577. No load dialog or filename was
confirmed. Exclude this session from measurements of the QS012 initial state.

| Question | Evidence still needed |
| --- | --- |
| Dimensions and origin | A confirmed QS012 load and measured outer bounds with a known coordinate reference |
| Record ordering | An identified map data source and consecutive records matched across a row or column boundary |
| Stagger | Independent comparisons of neighboring even and odd columns |
| Landmarks | Identifiable features on both parities and at an edge matched to source cells |

All four checks remain open. The diagnostic viewer's 11×7 grid and
odd-column convention supply no independent evidence for QS012.

### Issue #13 — QS012 source alternatives, 2026-12-15

[Continuation brief](https://github.com/steelwater/cyberstorm-touch/issues/13).
The explicit guest load remains **unconfirmed**. The previous shortcut
changed live state. That fails the reliable-input condition for another
attempt, so this pass used read-only file comparisons. The resumed battle
was excluded from all coordinate and initial-state checks.

The following local GOG 1.1 files identify this investigation. Hashes are SHA-256.

| File | Digest |
| --- | --- |
| CSTORM.EXE | `b9d950fe3682885943ae1e7fe1b68a1b1e7b9b0c6d44fa426459eb879965b181` |
| QSTART/QS011.CBS | `7b00e0cb626c887c1df228785a0e33b7fd6e7c256f2f26ffd0209ed0c78dea2c` |
| QSTART/QS012.CBS | `c6a75576e544ceacb4a81aa974e93d9afcc7649c1b95a75bc9e0eefb2fa10693` |
| QSTART/QS013.CBS | `eefcd3a6c54ab08a09410e4615c0420b332b82360635cb95800a67bbcc654b63` |

| Candidate | Reproducible observation | Interpretation limit |
| --- | --- | --- |
| Serialized map | Call at executable VA 0x45239E to 0x42B640. The reader takes 64 bytes, compares the word at +0x28 (four bytes) with a preexisting count, then reads 12 and 8 bytes per entry in separate arrays, each with count + 1 entries. Both reads check their lengths. | The caller passes the same stream to 0x433550 at 0x4523AC. Later data is plausible. The extra entry alone cannot identify a coordinate origin. |
| Separate resource | Case-insensitive ASCII scan of all 14 QS*.CBS found no .DAT, .CBM or PKX: literal. QS011 through QS013 also lack .MAP. | Numeric keys, names without extensions and other encodings remain possible. |
| Runtime generation | Resource call at 0x4347A2 precedes comparison of a runtime byte at +0x0F with 99. The two branches call 0x431F40 or 0x432160. Both reach 0x42F540 at 0x431F97 and 0x43228B. | A generation path exists. The link between a QS012 field and this runtime selector is unresolved. |

**Size-only falsification test.** For each byte offset s from zero through
file length minus 84 inclusive, read unsigned little-endian N at s + 40.
Require N > 0. Compute end = s + 64 + 20 × (N + 1). Counts for end at or
before EOF were 1,166 / 1,189 / 1,194 for QS011 / QS012 / QS013 respectively.
Zero positive counts ended exactly at EOF. This rejects only an unwrapped,
nonempty block in this layout occupying the file suffix. Accepting an empty
block would give the same spurious match at 29,919 in each file. The largest
fitting count in each was 1,360 at s = 2,571. This is a size bound on the
observed candidates, with no independent evidence of a grid there.

The four-byte values at file offsets 0x58, 0x5C, 0x60, 0x64 and 0x68
match across QS011–013. The corresponding field at 0x40 varies (82, 93,
102). The shared fields do not uniquely identify a map or its dimensions.

| QS012 property | Status | Missing discriminating evidence |
| --- | --- | --- |
| Dimensions | UNVERIFIED | A verified map count and independently derived width and height |
| Origin | UNVERIFIED | A boundary tied to a known source cell, including whether index zero is reserved |
| Record order | UNVERIFIED | Consecutive cells across a verified row or column break to distinguish traversal axes and reversal |
| Column stagger | UNVERIFIED | Neighbors across even and odd columns with independent vertical positions |
| Landmarks | UNVERIFIED | Two identifiable interior features on different parities and a boundary feature from a confirmed load |

Next trace the quick-start dispatcher to the first map initialization call.
Stop before decoding cells unless the stream position and preexisting count
can be tied to QS012, or a generation call can be tied to verified input
fields. The viewer's 11×7 rectangle supplies neither. No parser is justified.

Desktop interactive verification — BLOCKED by unreliable guest input.
Original-game comparison — PARTIAL. Owner/device testing — DEFERRED until
February 2027.

Automated verification — PASS. All 89 tests and compilation passed.

### Issue #13 follow-up — quick-start dispatch and stream boundaries

For the executable and QS011–013 hashes above, the filename format at
0x48B1B6 is referenced at 0x441034. The decimal index comes from the
caller record at +0x0C. Index 12 formats QS012.CBS. The successful path
passes the filename and zero to 0x478D52 at 0x44107C. On success the caller
continues through 0x465525 and 0x4656A4 at 0x44115F and 0x441176.

| File range (exclusive end) | Evidence |
| --- | --- |
| [0, 60) | 0x478E96 calls 0x476D78, which requests 0x3C bytes and checks CYB: and version. |
| [60, 29999) | 0x478F85 calls 0x43ECF8. At 0x43ED09–1C the read and length check both use 0x74F3. Loops use 126-byte strides with body-relative counts at +0x131B and +0x6FBF. QS012 has 20 and 12 respectively. |
| [29999, 30003) | 0x479448–5A requests four bytes and 0x479486 checks END:. The writer independently orders header, state, optional battle and trailer at 0x478C57–83. |

The intervening battle reader at 0x452340 returns immediately when its
context's first word is zero. Otherwise it requires 0x111D bytes before
the map reader at 0x45239E. The distributed files leave exactly four bytes
after state. This excludes a separate complete appended battle map in this
stream layout. The earlier size-only candidates fall inside other sections.
The state block could still hold a key, generation inputs or compact data.

The optional local check compares each manifest-listed file's envelope and
digest. It covers the supplied distribution only. The next evidence needed
is a data-flow link from the post-load mission setup to a resource or generator
selector. Stop before assigning coordinates without that link and independent
landmarks. Dimensions, origin, ordering, stagger and landmarks remain
UNVERIFIED. Explicit guest load remains unconfirmed. Desktop interaction
was NOT RUN due to the previous input failure. Original comparison is PARTIAL.
Owner testing is DEFERRED until February 2027.

### Issue #13 — post-load terrain initialization (15 December 2026)

The quick-start filename alone cannot identify a battlefield. The traced
path selects a world separately and builds terrain from a SCAPE resource
with clock-derived random state. Explicit QS012 guest load is **unconfirmed**.
This trace uses the GOG 1.1 CSTORM.EXE and QSTART/QS012.CBS identified
above. Addresses are executable virtual addresses. Field offsets are hex.

| Stage | Evidence and cross-check |
| --- | --- |
| Menu | 0x41D0CF–0x41D17C writes independent selections at +54 and +58. Calls at 0x402688 and 0x405163 pass the record starting at +4C. Its +0C formats the filename, while +08 is read at 0x44108B after loading. |
| Mission | 0x4410E9–0x441185 splits an ordinary world index into system and planet, initializes the slot at state +320 and selects slot 9. At 0x452591 the slot address agrees because 8 + 9 × 0x58 = 0x320. The file index is stored separately at slot +34. |
| World | 0x465726–0x465734 and 0x4654CC–0x465513 both recover the flat index from the system base and planet. 0x43B74C reads WORLDS.DAT and copies 104 bytes at 104 × index on the ordinary path. The special case for 99 is excluded. |
| Timing | 0x46554C stores GetTickCount() + 1 at slot +14 via 0x47ABC0 and import 0x515244. 0x45267A calls 0x462E3C, which copies 22 words of four bytes each to context +04. At 0x462EEE–0x462EFC context +18 accompanies world 0x4C9234 and map 0x4D3594 into 0x434770. |
| Terrain | 0x434783 adds 0x45 to the timing input and stores it at 0x51445C. World +04 feeds 0x4336D0. Byte +0F selects SCAPE by number. Values below 99 take 0x431F40 then 0x432100, others take 0x432160. Both paths format scape%d.dat, call 0x431BA0 (signature check at 0x431BE0) and invoke 0x42F540. |
| Sampling | Both paths pass the random state to helpers (0x431FD5 and 0x432211). On the lower path a conditional loop writes to buffer +98 at 0x43200D. 0x432050 samples that buffer using scaled, bounded coordinates with x as the major axis. 0x43482D–0x43486C halves doubled y before sampling and writes the upper three sample bits to runtime cell byte +01. |

The two storage orders matter. The sampling buffer uses x × side + row.
The destination advances **x first**. Neither establishes serialized CBS
cell order. The timing input can affect generation, but the trace does
not establish which landmarks change between runs.

#### Reproduce the resource checks

GOG 1.1 CYBDATA1.RBX SHA-256
`9d1f0dd01b8a957e71b65bca22057cd76afc3d7111002e58f2b4114970712538`.
Run from the checkout with the local installation. The system counts at
0x4A3C54 cover 23 ordinary indices. The remaining bytes of WORLDS.DAT
are outside this check. All 23 ordinals matched and all 15 distinct
resource names resolved with the expected signature.

```python
from hashlib import sha256
from cyberstorm.installation import Installation

with Installation("local-research/gog-1.1") as game:
    archive = game.archive("CYBDATA1.RBX")
    worlds = archive.read("WORLDS.DAT")
    assert len(worlds) == 2608
    assert sha256(worlds).hexdigest() == "f1e787e5da89a274ec707181cca6c2d6b47db3d33e93dde32c351804754f3923"
    selectors = set()
    for index in range(23):
        start = 104 * index
        assert int.from_bytes(worlds[start+4:start+8], "little") == index
        selectors.add(worlds[start+15])
    assert len(selectors) == 15
    for number in selectors:
        assert archive.read(f"SCAPE{number}.DAT")[:4] == b"\x88" * 4
```

#### Runtime geometry and QS012 limits

0x44B1B8–0x44B1C4 passes radius 31 for 0x4D3594. 0x42AE35–0x42AEC8
derives span 63, shift 6, stride 64 and count 4032. The fill loop at
0x4347E1–0x434878 visits 12-byte slots 1 through 4031. For each index
`i`, 0x42B290 gives `x = (i - 1) & 63`, `row = (i - 1) >> 6` and
`y = 2 * row + (x & 1)`. With absolute differences dx and dy from
(31, 63), 0x42B230 returns zero when `max(dx, (dx + dy) // 2) > 31`.
Otherwise it returns `1 + x + 64 * (y >> 1)`.

Enumerating that range and checking the inverse returned 2,977 in-radius
slots, matching 1 + 3 × 31 × 32. The center round-tripped at 2016.
Slots 32 and 4000 give (31, 1) and (31, 125) in doubled coordinates.
These are arithmetic checks only.

| QS012 question | Status | Verified runtime evidence and missing link |
| --- | --- | --- |
| Dimensions | PARTIAL | Radius 31 and padded stride 64 at initialization. No captured QS012 instance. |
| Origin | PARTIAL | Slot 1 maps to (0, 0) outside the mask. Screen orientation unknown. |
| Record order | PARTIAL | Runtime slots advance across rows. No serialized QS012 cell array identified. |
| Column stagger | PARTIAL | Odd columns add one doubled unit. Screen direction unconfirmed. |
| Landmarks | UNVERIFIED | No world and timing input paired with observed terrain. |

Next trace the SCAPE header reads at 0x431BA0 through the allocation
of the sampled buffer. Check offsets and size bounds against every
referenced resource before adding a reader. Stop before attaching any
map to QS012 without a confirmed selection, matching generation state
and independent landmarks on both parities and a boundary.

Local checks passed for 90 tests, compilation and 14 CBS plus 131 CBM
envelopes and digests. Desktop interaction was NOT RUN because guest input
remains unreliable. Original comparison is PARTIAL. Owner/device testing
is DEFERRED until February 2027.

### Issue #13 — SCAPE layout and terrain bounds (17 December 2026)

The GOG 1.1 archive identified above supplies the inputs for a generated
square buffer. The loader reserves the output first and copies only the
smaller input grids into the remainder of that allocation. This rules out
reading the first square of file bytes as a completed height field.

#### File offsets and loader evidence

Let H be the first byte after the name terminator and P = H + 28.
Offsets in this table are decimal unless prefixed by 0x. Runtime offsets
are relative to the SCAPE object.

| File range, end excluded | Runtime destination and evidence |
| --- | --- |
| [0, 4), [4, H) | Four 0x88 bytes and a NUL-terminated name with fewer than 80 bytes before NUL (0x431BE0–0x431C2D). |
| [H, P) | Seven unaligned little-endian 32-bit fields copied to +0x54, +0x58 (depth), +0x5C, +0x60, +0x64, +0x68 (N) and +0x94 (M) at 0x431C2F–0x431C5B. The verifier leaves four values opaque. |
| [P, P + N²) | Byte grid at +0x6C, copied at 0x431CE5. |
| [P + N², T) where T = P + 3N² | Two bytes per grid point at +0x70, copied at 0x431CFD. 0x431E04–0x431E35 uses signed bytes when adjusting grid values. |
| [T, T + 320) | Copies of 256, 32 and 32 bytes into +0xBC, +0x74 and +0x9C at 0x431D1C, 0x431D31 and 0x431D46. |
| [T + 320, T + 324) | Four 0x99 bytes observed on exact fits. The local check requires this marker. The traced loader releases its source after the last copy without checking the marker. |

At 0x431C7E–0x431CDD the allocation is M² + 3N² bytes. The pointers
at +0x98, +0x6C and +0x70 start at offsets 0, M² and M² + N².
The second input ends exactly at the allocation boundary. Separate
scratch requests at 0x42F551–0x42F589 are 16L and L² bytes for L = 2N − 3.

#### Independent bounds checks

The loops at 0x42FAD4–0x42FC07 visit odd scratch centers from 1 through
L − 2 on both axes. Their immediate neighbors fit [0, L − 1]. This gives
N − 2 origins per axis spaced by 2^(depth + 1). All observed depths are
3. At 0x42FD3C–0x42FDBD and the four calls at 0x431349, 0x43154D,
0x43176C and 0x43199D, each recursion level advances either axis by zero
or its current power of two. Enumerating origins 16k + a + b + c for
0 ≤ k < N − 2, a in {0, 8}, b in {0, 4}, c in {0, 2} gave every even
origin through M − 3. The 3×3 base write at 0x42FCCA–0x42FD34 ends at
most at (M − 1, M − 1). Thus M = 16(N − 2) + 1 fits exactly.

The sampler is a separate check. At 0x431C61–0x431C7C the shift counts
halvings of M >> 6 until at most one remains. 0x432050–0x432095 masks
each coordinate to six bits, shifts left and caps at M − 1. Enumerating
all 4,096 masked pairs per size gave these inclusive offsets from +0x98.

| N | M | Shift | Maximum sample | Last output byte | Total allocation | Ordinary resources |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 129 | 1 | 16,380 | 16,640 | 16,941 | 8 |
| 18 | 257 | 2 | 65,016 | 66,048 | 67,021 | 7 |
| 34 | 513 | 3 | 259,056 | 263,168 | 266,637 | 0 |

Run `python3 -m tools.verify_local /path/to/data --scapes` on the pinned
installation. All 15 ordinary resources passed. Applying the same
`check_scape` to every SCAPE*.DAT entry in CYBDATA1.RBX gave 25 exact
fits out of 27. Neither exception occurs among the 23 ordinary selectors.

| Entry | Observation | SHA-256 |
| --- | --- | --- |
| SCAPE14.DAT | 1,308 bytes. T = 1,016. The marker begins 32 bytes early. The final copy would extend 28 bytes past the entry. | `45399d57599174b7f9e33f9eb0347a83d4d42e600bd9d9daa1b0354a18c42c75` |
| SCAPE15.DAT | 670 bytes. T = 345. One extra zero precedes the marker. | `bcfc65b3ee1d70b92f9fd5c086aad2bbebefe9ae6362c4baa940081a665ac134` |

Both layouts are rejected. Their intended use remains unknown. These
checks cover source extents, allocation sizes, subdivision output and
sampling bounds for the observed shapes. They do not validate every
generator input or establish a safe general decoder.

QS012 load remains unconfirmed. Dimensions, origin, ordering and stagger
remain PARTIAL for that scenario. Landmarks remain UNVERIFIED. Next check
whether saved battle state preserves the world and timing inputs together
with a generated map. Stop before assigning QS012 coordinates without
matching provenance and independent landmarks. Desktop interaction was
NOT RUN due to unreliable guest input. Original comparison remains PARTIAL
and owner/device testing remains DEFERRED until February 2027.

### Issue #13 — active-battle save boundaries (17 December 2026)

The traced writer persists the current map and a copy of the mission
inputs in the same active-battle stream. The map can reflect changes
during play. The saved timing field alone cannot establish a pristine
generated battlefield. An explicit QS012 load remains **unconfirmed**.

Rechecked the GOG 1.1 executable and QSTART/QS012.CBS hashes above.
All 14 CBS and 131 CBM files in that distribution have mode zero and
version 0xCA54. None supplies a positive active-battle fixture. No active
save was found in the local research or reference folders. The following
is static evidence from the paired writer and reader, checked with
synthetic records. Addresses refer to the same executable as above.
All lengths are bytes and ranges exclude their end.

| Stream position | Evidence and cross-check |
| --- | --- |
| [0, 60) | 0x478BE3–0x478C35 sets active mode 1 at +8 and kind 2 or 3 at +12. 0x476D44 and 0x476D78 select version 0xEB88 at 0x4A4240 for nonzero mode. 0x478EF2 tests mode 1 on the normal load path. |
| [60, 29999) | 0x43EDF0 writes the same 0x74F3 state bytes read by 0x43ECF8. The signed 16-bit selection at state +0x410 indexes slots at +8 with stride 0x58 (0x452591). |
| [29999, 34380) | 0x4524C0 and 0x452340 transfer runtime [0x10, 0x112D). At 0x44B350 the world ordinal goes to runtime +0x2D6, hence file offset 30709. 0x45240A uses it for the world lookup on restore. Runtime +0x10F1 at file offset 34320 gates extra blocks. |
| Three variable sections | Each begins with a four-byte count. 0x456320/0x4563D0 transfer 152 bytes per unit plus the tails below. 0x457200/0x457250 transfer 111 bytes per record for counts below 250. 0x460040/0x4600E0 transfer 67 per record for counts below 500. |
| Map at A | 0x452525/0x45239E call 0x42B6F0/0x42B640. Relative ranges [0, 64), [64, 48460), [48460, 80724) contain the header and two separate arrays of 4,033 records each, first 12 then 8 bytes wide. |
| A + 80724 | 0x4335D0/0x433550 transfer a four-byte count and two arrays of count + 1 bytes. 0x44B8FE binds the map, 0x432FE9 copies its count. Each block occupies 8,070 bytes. |
| Optional extension | 0x460F50/0x460E50 transfer nine more such blocks, 0x120 bytes and three four-byte words when the gate is nonzero. |
| Mission at A + 88794 or A + 161724 | 0x452554/0x4523CD pass 0x4DD0C0 to 0x462D9A/0x462D31. Both transfer 0xA8 bytes before calling further serializers. The helper stops here. |

Unit allocation at 0x456200 reserves 0xED80 bytes for 400 records.
A signed value at unit +0x10 at or below −9999 adds 267 and 126 bytes.
Zero adds only 267. A nonzero four-byte field at +0x52 independently
adds 1,172 bytes. The helper uses it solely as a presence flag and never
dereferences saved pointers. A fixed map offset would miss these tails.

The constructor at 0x42AE35–0x42AF15 and the reader's comparison at
0x42B677 independently constrain the count to 4,032 for this layout.
The helper checks geometry before advancing. The first array starts at
A + 64 and keeps slot zero. For an in-mask doubled coordinate, the byte
offset is A + 64 + 12 × (1 + x + 64 × (y >> 1)). The terrain initialization
write identified earlier is one byte further in. The final extra slot's
purpose remains unknown. No screen or landmark mapping follows from this.

At 0x452674–0x45267A and 0x462E44–0x462E50 the selected 88-byte slot
is copied into mission +4. This places system and planet at +4 and +8,
the timing input at +0x18 and the quick-start number at +0x38 on the
quick-start path. The timing offset agrees with 0x462EEE. The helper
reports these raw values separately. A file index of 12 alone cannot
establish that the player selected QS012 or that the inputs stayed unchanged.

Reproduce with `python3 -m unittest discover -s tests -p test_battle_prefix.py`.
Synthetic tests cover both mission offsets, unit tails, geometry, parity,
row order, count limits and truncation. The helper accepts an incomplete
suffix by design. It cannot certify a complete save.

QS012 dimensions, origin, record order and stagger remain PARTIAL.
Landmarks remain UNVERIFIED. Desktop interaction was NOT RUN due to
unreliable guest input. Original comparison is PARTIAL. Owner/device
testing remains DEFERRED until February 2027. Next compare the selected
state slot and mission copy against a confirmed active save and check
independent landmarks across both parities and a boundary. Stop before
binding terrain to gameplay without that evidence.

#### PR #17 review follow-up — comparing the selected slot

The signed selection at file offset 1100 (60 + 0x410) needs a separate
bounds check. At 0x440DEA–0x440DFD the ordinary setter accepts 0 through
8 and substitutes zero otherwise. The quick-start path writes 9 directly
at 0x441185. Slot 9 spans file bytes [860, 948), ending exactly where
state +0x378 begins. At 0x43D768 the program also writes −1. The special
−9 argument at 0x441216 selects a separate copy at state +0x3A4 in
that routine. Neither negative value establishes a selected array slot.

Call `tools.battle_prefix.compare_selected_slot(data)` on the same bytes
as the prefix check. It validates the prefix first, then compares all 88
bytes at 68 + 88 × selection with mission [4, 92). The independent copy
at 0x43EF92–0x43EFAB corroborates the source address and 22-word length.
The result contains the signed selection and zero-based differing byte
offsets relative to the slot. An empty tuple means byte equality. A
selection outside 0–9 returns `None` for the offsets. No fallback slot
is substituted. A difference is evidence to investigate, not a reason
to reject the save.

For a future confirmed capture, record the file digest, build, explicit
selection and whether play had begun. Check offsets 0, 4, 20 and 52
(system, planet, timing and file field, each four bytes) alongside the
remaining bytes. Even complete equality cannot identify QS012 by itself.
Compare two independent interior landmarks of opposite column parity
and one boundary landmark against the same capture before binding cells.
The available references yielded no confirmed active save. Positive
comparisons remain synthetic and the QS012 evidence status is unchanged.

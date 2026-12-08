# February 2027 owner testing backlog

Milestone 4 is in progress. Owner playtesting is deferred until February 2027.
Use the tested commit from the eventual movement PR for gameplay checks.
The PR and build reference are pending.

| Platform | Steps | Expected result |
| --- | --- | --- |
| Android touch | Open a battlefield, pan, pinch to zoom, and tap a hex. Once movement is available, select a unit, preview an adjacent destination, cancel, then preview and confirm. | Gestures remain distinct. Cancel preserves position and energy. Confirm moves once and updates energy according to the approved rules. |
| Desktop and ultrawide | Resize from a standard window to an ultrawide layout. Pan and zoom, then pick the same visible hex with the mouse. Once movement is available, preview and confirm a move, then turn in place. | Picking stays aligned across sizes. The move reaches the previewed hex. Turning updates facing and leaves the unit on its hex. |
| Supported original game | With one configuration, record reactor and battery before and after an adjacent move, a turn, and an attempted action with insufficient reactor energy. Record any message and whether position or facing changed. | Capture observable behavior and balances for the comparison record. |

December 8, 2026 verification:

- Automated verification — PASS. All 82 tests passed. The battlefield command
  line check loaded 77 hexes, five objects and 38 frames.
- Codex desktop verification — PASS for native launch and rendering at 1024×768
  and 1680×720 (20 frames each). Interactive controls and visual layout checks
  remain pending.
- Original-game comparison — PARTIAL. The December 5 recording shows an
  adjacent move and a battery draw during a stance change. It leaves movement
  and turning authorization under low reactor energy unresolved.
- Owner device/playtesting — DEFERRED UNTIL FEBRUARY 2027.

For the original-game session, also attempt a move into an occupied hex. Record
the occupant's team, the preview, the confirmation result, and any message.
Use the same selected unit and configuration for the before/after energy checks.

See the [Milestone 4 research notes](../research/milestone-4.md) for context.

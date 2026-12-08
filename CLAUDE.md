# KH Builder (Kingdom Hall AV Manual Builder)

Single-file vanilla HTML/CSS/JS app. Edit `src/app.html` and `data/library.json`, then run `python3 build.py` to produce `index.html` (the deliverable; library is embedded at the `/*LIB*/` placeholder). No framework or build tooling.

## Product vision
A dynamic AV instruction-manual builder used by many Kingdom Halls. Each hall describes its gear and connections; a manual (PDF-exportable) is generated from templates and adapts to that setup. The user works one function at a time. Ask pointed questions at each step; offer visual options. The user gives me coding control.

## Current focus: Hall Setup (everything else hidden)
Categories (Audio, Video, Network, Security Cameras, Computers, Power) -> equipment cards -> per-device jack pages with type-aware connect pull-downs -> drag-and-drop graph editor. Hidden for now: manual reader, PDF export, guided wizard, auto diagram and cable list (old code in `archive/index_v01.html` reader prototype and `archive/index_v02.html` wizard/diagram version). Zoom, Troubleshooting and Equipment care are manual chapters, not part of Setup.

## Implemented rules
- State `S` in localStorage key `khs`; setup export/import JSON (`app:'kh-setup'`).
- Port directions in/out/bi (rj45, sfp, PC USB are bi). `dirOK`, `fits`, `candidates` give type-valid free targets in ANY category. One connection per jack on both ends. Connection `{id,a,b,cable,via?}`; `a` = source side.
- Inputs on the left, outputs on the right, unless the card is flipped (`i.flip`, toggled by the ⇄ title-bar button): `sideOf` mirrors the logical side, so l.L/l.R are always physical. Bi jacks start at bottom of card and jump sides dynamically to match the originating jack. Image-card `pp` x is stored unflipped and mirrored on read/write.
- Instance `{iid,lib,cname?,cat?,loc?,ports?,img?,imgAR?,pp?,cw?,flip?}`; ports are customizable per device (add/remove/reorder/relabel). `S.locs` location list; `S.locc` {name: hex} color overrides (default `LOCPAL` by index, via `locColor`), set by the swatches on the Locations card, saved and exported. Graph cards with a location get class `lc` and `--lc` (tinted header, colored border).
- Port `{id,label,dir,type,sig?,phantom?}`: `sig` is '' (shown as Null), 'line' or 'mic' on analog audio jacks; `phantom` (true/absent) on XLR, screw terminal and mic wire jacks. Both set in Customize jacks.
- XLR 3-pin and 3-pin screw terminal connect to each other and to themselves via library cables (`xlr_scr`, `xlr_scr_m`, `scr_scr`). Bare mic wire connects to both (`mic_wire_xlr`, `mic_wire_scr`) as well as to itself.
- Power: port types `ac` (AC power 120V) and `dc` (DC power, adapter). Cables `ac_cord`, `ac_ext` (ac-ac) and `dc_adapter` (ac outlet to dc input). Powered devices have a `pwr` "Power in" jack (ac, or dc for wall-wart gear: BLX24R, listening transmitter, charger, AViPAS, Blackmagic converters/distribution); USB-powered, PoE, battery and passive items have none. Category `Power` holds the wall outlet (new `wall_outlet`), 12-outlet surge protector, Furman M-8x2 (9 outlets) and rack UPS (6 outlets, count is a guess). Saved instances with customized ports don't pick up the new jack automatically.
- Graph: absolute cards on a canvas sized by `S.cv` {w,h} (default 2400x1800, `CVW()`/`CVH()`; saved and exported). It auto-grows (`growTo`) when cards or waypoints are dragged past the right/bottom edge, and the `#cvgrip` corner handle resizes it (not below the content). Hall setup page has a Graphical editor button by the heading. SVG lines overlay above cards (z 5), jack dots z 6. Drag jack to another card = picker of matching jacks; drag line end off = remove; onto another jack = move. Add equipment from graph. Category filter. Undo. Toolbar Labels toggle (`SHOWLBL`, localStorage `khs_lbl`) hides the cable labels on lines. The Auto-arrange button was removed at the user's request (`arrange()` is still used by the sample hall).
- Image upload per card: enables free placement of jack nodes on the image and card resizing.
- Zoom/pan: `GZ` (0.25-2, localStorage `khs_z`); `#cv` scrolls `#cvs` (sized CVW()*GZ x CVH()*GZ), which holds `#cvi` scaled by CSS transform. `cpt(e)` returns unscaled canvas coords, so all drag math stays in canvas units. Popups counter-scale. Plain mouse wheel (no modifier) or pinch zooms at the pointer; toolbar -, +, Fit, 100%; keys + - 0. Pan by dragging empty canvas, space+drag, middle button, or one finger on touch.
- Lines: drag a line to add a waypoint; drag waypoint to move; double-click to remove; popup has cable select, Reset path, Delete. Waypoints are absolute canvas coords (do not follow card moves).
- Selection: `SEL` (Set of iids, not saved) shown as `.gc.sel`. Box select = Shift/Ctrl/Cmd+drag on empty canvas, or plain drag when the Select toolbar toggle (`SELM`) is on; plain empty-canvas drag still pans otherwise. Shift/Ctrl/Cmd+click a card toggles it; Ctrl/Cmd+A selects all shown; Esc or a click on empty canvas clears. Cards drag by title or any empty part; dragging a selected card moves the whole group (clamped at the top/left edge; the canvas grows right/down) plus waypoints of lines whose both ends are in the group. Ctrl/Cmd+drag on a selected card duplicates every selected card (`startDup`/`moveDup`: deep copy with new iid, ports and jack settings copied, no connections) and drags the copies; Ctrl/Cmd+click without moving still toggles. Undo (`snap`) stores conns, positions and the instance id list (undo removes duplicated cards).

## Known gaps / ideas
- 32 of 34 items with ports are "ports unverified" (from general knowledge, not spec sheets). Verify against manuals.
- No remove-equipment or add-jack directly on graph cards (only in the device page).
- Images stored as data URLs in localStorage (~5 MB limit). Image cards may overlap neighbors (move them by hand).
- Waypoints should ideally follow card moves.
- Docs artifact "Kingdom Hall AV manual: Chapter 1, Audio (draft)" (claude.ai/artifact/CeF2ezQK9CMoqQmmGtMC7r): 7-page draft with {placeholders} and [Review] notes.
- Source gear list: LDC_LV_AV_Items.xlsx (LDC AV low-voltage supplies).

## Testing
Playwright headless tests in `tests/` (t2-t8.py; they point to file:///home/claude/index.html and a scratchpad path, so adjust paths). Run Python with `python3 -I`. Load the sample hall via the "Load sample hall" button.

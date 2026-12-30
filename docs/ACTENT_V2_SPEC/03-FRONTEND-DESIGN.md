# Frontend design
Decisions: F01 F02 F03 F06 P04 P05. Requirements FR-01 FR-02 FR-03 FR-04 FR-07 FR-08 FR-09.

## Workspace
Top navigation Matrix / Intentions / Insights / Settings. Matrix default. Compact capture and filters above dominant canvas; inspector appears on selection and closes without losing context. Today and Inbox are filters; Focus, AI, capacity and friction are contextual panels. No separate Today dashboard. On narrow screens use a sheet and accessible list/coordinate controls when spatial density prevents usable interaction. Same data and actions on all devices.

## Coordinate contract
Importance integer 1–7 increases downward; urgency integer 0–12 increases rightward; center (4,6). For drawable bounds left L, top T, width W, height H: x=L+W*u/12; y=T+H*(i-1)/6. Inverse rounds and clamps to legal values; define deterministic tie rule (candidate half-up). W,H must be positive; account for actual bounding rect, scroll and CSS scaling. 91 legal combinations. Node anchor is business position; label displacement is visual only. Stable label ordering by selected state then stable ID; bounded offsets, collision detection, overflow disclosure; never mutate coordinates to avoid overlap. Test dense same-coordinate clusters and zoom.

## Interaction contract
Pointer down on drag handle captures pointer; threshold distinguishes click from drag; move previews only; pointer up commits one snapped mutation; Escape/pointercancel restores original. No drag-only operation: coordinate controls and keyboard moves. Preserve text editing and native browser shortcuts. Undo uses server-confirmed prior values and expected current version; conflict requires explicit resolution, not overwrite. Inline title edit validates nonblank; Enter commits, Escape cancels; IME composition must not trigger submit. Inspector restores focus on close. Touch scrolling must remain available outside drag handles. Provide accessible name, status, coordinates and keyboard instructions; announce committed changes, not every frame.

## State and migration
Server authoritative; separate draft, request, proposal, visual state. On timeout retain draft and retry same idempotency key where applicable; on 409 fetch current state and show comparison. Ignore stale responses after account/session changes. No silent offline success. Start with existing HTML/CSS/JS: extract API/state/coordinate pure functions and tokens, freeze baseline tests/screenshots. Prototype React/TS/Vite in isolation; compare bundle, interaction latency, correctness, maintenance and accessibility. Adopt incrementally only with evidence; otherwise retain modular vanilla. No mandatory Redux, UI kit, graph framework or animation library.

## Responsive and accessibility
Candidate widths 320, 390, 768, 1024, 1440 CSS px; test content rather than device names, 200% zoom and reflow. P0 real macOS Safari and Chrome; VoiceOver and trackpad manual acceptance. Tablet/mobile touch and keyboard alternatives; Windows/Android/Firefox support matrix is provisional. WCAG 2.2 AA target: semantic HTML, visible focus, contrast, target size, no color-only status, accessible dialogs, non-drag alternatives, reduced motion. Spatial exception does not remove need for accessible operations. Reference https://www.w3.org/TR/WCAG22/ . Automated scans do not certify compliance.

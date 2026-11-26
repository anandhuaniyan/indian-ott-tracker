# Property Empire Indian labels — local verification

Implemented locally; NOT deployed. Exactly 40 spaces retained: 22 properties, four transports, two utilities, and twelve unchanged special spaces. Group order reflects game pricing only, not actual property values or city rankings.

## Final mapping (stable zero-based board indexes)

- Group 1 / brown: 1 Fort Kochi ($60); 3 Munnar ($60).
- Group 2 / blue: 6 Mysuru ($100); 8 Hampi ($100); 9 Puducherry ($120).
- Group 3 / pink: 11 Madurai ($140); 13 Visakhapatnam ($140); 14 Panaji ($160).
- Group 4 / orange: 16 Shimla ($180); 18 Darjeeling ($180); 19 Rishikesh ($200).
- Group 5 / red: 21 Varanasi ($220); 23 Amritsar ($220); 24 Agra ($240).
- Group 6 / yellow: 26 Udaipur ($260); 27 Jaipur ($260); 29 Hyderabad ($280).
- Group 7 / green: 31 Chennai ($300); 32 Bengaluru ($300); 34 New Delhi ($320).
- Group 8 / purple: 37 Kolkata ($350); 39 Mumbai ($400).
- Transports ($200 each): 5 Howrah Junction (board: Howrah Jn); 15 New Delhi Railway Station (New Delhi RS); 25 Chennai Central (Chennai Ctl); 35 Mumbai CSMT (Mumbai CSMT).
- Utilities ($150 each): 12 Electricity Works; 28 Water Works.

## Authority and room compatibility

`app/core/games/property_empire.py` is authoritative. Public snapshots supply the current board definition to both human and computer modes. Ownership, positions, auctions and trades use numeric indexes, not names. No rooms, ownership or database records were reset or rewritten.

Legacy activity text is translated only in known tile-name slots during public-state projection. Stored history and player names remain unchanged, including players named Slums, Alley or Park. New messages use authoritative Indian names. Purchase, auction, selected-tile, portfolio and multiplayer labels already consume that same public board. Only printed transport faces use short labels; accessibility labels, title text and details retain full names.

## Actual verification

- Backend: `pytest tests/test_property_indian_names.py tests/test_games.py tests/test_multiplayer_upgrade.py -q`: **111 passed**, 24 existing framework/deprecation warnings. Added 32 checks for exact mapping, a frozen deployed-board mechanics fingerprint, 28 legacy aliases and saved-room restoration across Easy/Normal/Hard.
- Scoped frontend: **45 test files / 576 tests passed**. Vite production build succeeded (120 modules). Existing React Router `use client` bundling warnings only.
- Build staged from the deployed mobile-release frontend baseline, overlaying only PrintedBoard source and its test. Unrelated working-tree frontend changes and SEO configuration were not bundled. No CSS, nginx, artwork or mobile-fit implementation was changed.
- Production-build touch harness: Property Empire passed at 320, 360, 375, 390, 412 and 430px; landscape 812×375, tablet 768×1024 and 1440×900. Genuine isolated two-user invite/join/start/action broadcasts, purchases, tile dialogs, optional zoom/pan, resize, Normal computer mode, six-player Easy/Normal/Hard fixtures and reconnect/reload checks completed.
- Dedicated label browser checks: 320, 390, 430 and native-pointer 1440px; all 40 tile buttons, square-board fit, no page overflow, all four short transport labels and full transport details passed.
- Passing browser reports contain no page errors, console errors or HTTP 5xx. Initial QA failed solely because its selector still expected Boardwalk. The selector now follows the authoritative snapshot; the clean repeat passed. Initial evidence retained separately.
- Physical Android/iPhone checks remain outstanding. Browser emulation is not physical-device sign-off.

## Files changed for this task

- `app/core/games/property_empire.py`: authoritative names, short-label metadata and legacy activity projection.
- `frontend/src/games/PrintedBoard.jsx`: optional short printed label, full-name title fallback.
- `frontend/src/games/PrintedBoard.test.jsx`: short/full label regression.
- `tests/test_property_indian_names.py`: mapping/mechanics/saved-room regression tests.
- `scripts/games_mobile_touch.cjs`: authoritative property selector and optional multiplayer game filter.
- `scripts/property_indian_labels_qa.cjs`: focused local production-build browser checks and screenshots.
- This report.

## Evidence and future release scope

Evidence: `tmp/property-india-20261009/evidence/property-results-final.json`, `indian-label-results.json`, `property-empire-touch-390.png`, and `indian-board-320.png`, `indian-board-390.png`, `indian-board-430.png`, `indian-board-1440.png`. Unobstructed board-only crops: `indian-board-only-{320,390,430,1440}.png`.

Future release requires **API game module plus frontend build**, not a frontend-only image: backend names are authoritative. Runtime source changes are limited to PropertyEmpire's Python module and PrintedBoard.jsx. No migration, worker change, database reset, new assets or nginx/SEO change is required. Build/release must reconcile with then-current production files; never deploy the entire unrelated dirty working tree. Local frontend artifact: `tmp/property-india-20261009/stage-frontend/dist`.

Physical checks before sign-off: Android Chrome and iPhone Safari portrait/landscape; open all transport details, buy/auction/manage a property, invite a second isolated test user, reconnect after a network interruption, pan only the enlarged board, confirm ordinary page scrolling and browser-bar/safe-area behavior. Do not submit production scores or send notifications.

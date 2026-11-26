# CineGuess OTT — Production Release

Released 3 October 2026 (Asia/Singapore). URL: https://otttracker.in/games/cine-guess

- DEPLOYED: YES
- TOTAL_GAMES: 19
- FRONTEND_IMAGE: sha256:52e80c49c60c (new) replaced sha256:b45c265b8495
- CONTAINER: indian-ott-tracker-frontend-1 | Healthy
- HTTP_200: PASS on /games/cine-guess
- TESTS: 337 frontend + 39 backend = 376 all passed

## Quality upgrades
- Movies: 37 ? 60 (20 easy / 20 medium / 20 hard)
- Balanced selection: 2 easy + 2 medium + 1 hard per 5-round game
- Blurred poster visual clue (TMDB, progressively sharpens)
- 9 OTT platforms (added Apple TV+)
- Daily cycle: 60 unique days

## Assets in nginx
- CineGuess-ZVSBFq-n.js
- CineGuess-oDyVx6y7.css
- cineGuessData-C3-t82C2.js

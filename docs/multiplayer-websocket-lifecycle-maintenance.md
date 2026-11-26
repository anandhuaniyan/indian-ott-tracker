# Future maintenance — not implemented

Make multiplayer WebSocket transport lifecycle disconnect-safe and idempotent.

Reference: [disconnect investigation](websocket-disconnect-investigation-20261012.md).

The exact pre-existing race is classified BENIGN_CLEANUP_RACE, not introduced by the controlled Multiplayer + Chess release. This item does not authorize a production change.

Future implementation should terminate the transport loop when Starlette application state is disconnected before another receive, narrowly handle already-closed transport sends, and preserve existing finally cleanup. Do not broadly catch RuntimeError.

Regression coverage should include failed broadcasts, receive races, voice leave, PONG-after-close, concurrent peers, reconnect, and repeat cleanup. Verify registry/voice cleanup, no ghost peer, no stuck turn, no duplicate rating/result, and no resource leak.

Status: recorded only; NOT IMPLEMENTED.

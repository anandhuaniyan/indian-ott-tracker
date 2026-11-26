// @vitest-environment jsdom
import {act, cleanup, renderHook} from "@testing-library/react";
import {afterEach, beforeEach, expect, it, vi} from "vitest";
import {useMultiplayer} from "./useMultiplayer";

let sockets;
class Socket {
  static OPEN = 1;
  constructor(url) { this.url = url; this.readyState = 0; this.send = vi.fn(); this.close = vi.fn(); sockets.push(this); }
  open() { this.readyState = 1; this.onopen?.(); }
  message(data) { this.onmessage?.({data: JSON.stringify(data)}); }
}
beforeEach(() => { sessionStorage.clear(); sockets = []; vi.useFakeTimers(); vi.stubGlobal("WebSocket", Socket); });
afterEach(() => { cleanup(); vi.useRealTimers(); vi.unstubAllGlobals(); });

it("sends the slug handshake only after the socket opens", () => {
  const {result} = renderHook(() => useMultiplayer("five-lines"));
  act(() => result.current.connect("abc234"));
  expect(sockets[0].send).not.toHaveBeenCalled();
  act(() => sockets[0].open());
  expect(JSON.parse(sockets[0].send.mock.calls[0][0])).toEqual({action:"JOIN_ROOM", payload:{game_key:"five-lines"}});
  act(() => sockets[0].message({state:"LOBBY", you:"1"}));
  expect(result.current.connected).toBe(true);
});

it("rejects malformed codes without opening a connection", () => {
  const {result} = renderHook(() => useMultiplayer("color-clash"));
  act(() => result.current.connect("../bad"));
  expect(sockets).toHaveLength(0);
  expect(result.current.error).toContain("six-character");
});

it("ignores stale callbacks and cleans all heartbeats on unmount", () => {
  const {result, unmount} = renderHook(() => useMultiplayer("color-clash"));
  act(() => result.current.connect("ABC234"));
  const staleOpen = sockets[0].onopen;
  act(() => result.current.connect("DEF567"));
  act(() => staleOpen());
  expect(sockets[0].send).not.toHaveBeenCalled();
  act(() => sockets[1].open());
  act(() => vi.advanceTimersByTime(25000));
  // The initial handshake timed out without state; no heartbeat survives.
  expect(result.current.status).toBe("disconnected");
  unmount();
  expect(vi.getTimerCount()).toBe(0);
});

it("reconnects to the same room and leaves explicitly", () => {
  const {result} = renderHook(() => useMultiplayer("reverse-chaos"));
  act(() => result.current.connect("ABC234"));
  act(() => sockets[0].open());
  act(() => sockets[0].message({state:"PLAYING", you:"1"}));
  act(() => result.current.reconnect());
  expect(sockets[0].close).toHaveBeenCalledOnce();
  act(() => sockets[1].open());
  act(() => result.current.leave());
  expect(JSON.parse(sockets[1].send.mock.calls.at(-1)[0]).action).toBe("LEAVE_ROOM");
  expect(result.current.gameState).toBeNull();
  act(()=>vi.advanceTimersByTime(0)); // Flush jsdom's queued StorageEvents, not socket timers.
  expect(vi.getTimerCount()).toBe(0);
});

it("clears the previous game when switching to a different room", () => {
  const {result} = renderHook(() => useMultiplayer("property-empire"));
  act(() => result.current.connect("ABC234"));
  act(() => sockets[0].open());
  act(() => sockets[0].message({state:"LOBBY", you:"1"}));
  act(() => result.current.connect("DEF567"));
  expect(result.current.gameState).toBeNull();
});

it("resumes the last confirmed room on reload without recreating it", () => {
  sessionStorage.setItem("ott.games.room.color-clash","ABC234");
  const {result}=renderHook(()=>useMultiplayer("color-clash"));
  expect(sockets).toHaveLength(1);
  act(()=>sockets[0].open());
  expect(JSON.parse(sockets[0].send.mock.calls[0][0]).action).toBe("JOIN_ROOM");
  act(()=>sockets[0].message({state:"PLAYING",you:"1"}));
  act(()=>result.current.leave());
  expect(sessionStorage.getItem("ott.games.room.color-clash")).toBeNull();
});

it("does not restore rooms from a different game", () => {
  sessionStorage.setItem("ott.games.room.color-clash","ABC234");
  renderHook(()=>useMultiplayer("five-lines"));
  expect(sockets).toHaveLength(0);
});

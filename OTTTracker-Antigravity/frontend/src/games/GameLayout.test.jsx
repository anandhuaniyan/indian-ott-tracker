// @vitest-environment jsdom
import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { useGameRun } from "./GameLayout";
import { gameApi } from "./gameApi";
vi.mock("./gameApi", () => ({
  gameApi: {
    leaderboard: vi.fn(),
    personalBest: vi.fn(),
    session: vi.fn(),
    submit: vi.fn(),
  },
}));
const deferred = () => {
  let resolve;
  const promise = new Promise((r) => (resolve = r));
  return { promise, resolve };
};
beforeEach(() => {
  vi.clearAllMocks();
  gameApi.leaderboard.mockResolvedValue({ leaders: [] });
  gameApi.personalBest.mockRejectedValue(new Error("Unauthenticated"));
  gameApi.session.mockResolvedValue({ can_submit: false });
  gameApi.submit.mockResolvedValue({
    personal_best: 50,
    leaders: [],
    new_personal_best: true,
  });
});
describe("shared score lifecycle", () => {
  it("never creates a session or submits a Remix score, then allows a fresh Classic run", async () => {
    gameApi.session.mockResolvedValue({
      can_submit: true,
      session_token: "classic",
    });
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin({ localOnly: true }));
    await act(async () => result.current.finish(900));
    expect(gameApi.session).not.toHaveBeenCalled();
    expect(gameApi.submit).not.toHaveBeenCalled();
    expect(result.current.result).toEqual({
      local: true,
      variant: "remix",
      progressSaved: true,
    });
    expect(result.current.best).toBe(0);
    act(() => result.current.begin());
    await act(async () => result.current.finish(50));
    expect(gameApi.submit).toHaveBeenCalledWith("snake", "classic", 50);
  });
  it("does not overwrite a saved leaderboard with a late initial fetch", async () => {
    const pending = deferred();
    gameApi.leaderboard.mockReturnValue(pending.promise);
    gameApi.session.mockResolvedValue({
      can_submit: true,
      session_token: "fresh",
    });
    gameApi.submit.mockResolvedValue({
      personal_best: 50,
      leaders: [{ rank: 1, player: "Maya", score: 50 }],
    });
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    await act(async () => result.current.finish(50));
    await act(async () => pending.resolve({ leaders: [] }));
    expect(result.current.leaders).toHaveLength(1);
  });
  it("does not create a session before Play", async () => {
    renderHook(() => useGameRun("snake"));
    await waitFor(() => expect(gameApi.leaderboard).toHaveBeenCalled());
    expect(gameApi.session).not.toHaveBeenCalled();
  });
  it("waits for its token and submits only once", async () => {
    const pending = deferred();
    gameApi.session.mockReturnValue(pending.promise);
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    let finished;
    act(() => {
      finished = result.current.finish(50);
      result.current.finish(60);
    });
    expect(gameApi.submit).not.toHaveBeenCalled();
    await act(async () => {
      pending.resolve({ can_submit: true, session_token: "test-token" });
      await finished;
    });
    expect(gameApi.submit).toHaveBeenCalledTimes(1);
    expect(gameApi.submit).toHaveBeenCalledWith("snake", "test-token", 50);
    expect(result.current.best).toBe(50);
  });
  it("does not submit a stale run after restarting", async () => {
    const pending = deferred();
    gameApi.session.mockReturnValueOnce(pending.promise);
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    let done;
    act(() => {
      done = result.current.finish(100);
      result.current.begin();
    });
    await act(async () => {
      pending.resolve({ can_submit: true, session_token: "stale" });
      await done;
    });
    expect(gameApi.submit).not.toHaveBeenCalled();
    expect(result.current.result).toBeNull();
  });
  it("shows anonymous results without claiming a saved best", async () => {
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    await act(async () => result.current.finish(20));
    expect(result.current.result.anonymous).toBe(true);
    expect(result.current.best).toBe(0);
    expect(gameApi.submit).not.toHaveBeenCalled();
  });
  it("reports network failure instead of claiming anonymous success", async () => {
    gameApi.session.mockRejectedValue(new Error("Offline"));
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    await act(async () => result.current.finish(20));
    expect(result.current.result.error).toBe("Offline");
  });
  it("loads the leaderboard even if Play is pressed before it resolves", async () => {
    const pending = deferred();
    gameApi.leaderboard.mockReturnValue(pending.promise);
    const { result } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    await act(async () =>
      pending.resolve({ leaders: [{ rank: 1, player: "Maya", score: 80 }] }),
    );
    expect(result.current.leaders).toHaveLength(1);
  });
  it("does not submit when unmounted while awaiting a token", async () => {
    const pending = deferred();
    gameApi.session.mockReturnValue(pending.promise);
    const { result, unmount } = renderHook(() => useGameRun("snake"));
    act(() => result.current.begin());
    let done;
    act(() => {
      done = result.current.finish(50);
    });
    unmount();
    await act(async () => {
      pending.resolve({ can_submit: true, session_token: "gone" });
      await done;
    });
    expect(gameApi.submit).not.toHaveBeenCalled();
  });
});

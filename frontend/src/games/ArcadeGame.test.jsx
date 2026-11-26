// @vitest-environment jsdom
import React from "react";
import {
  act,
  fireEvent,
  render,
  screen,
  cleanup,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import ArcadeGame from "./ArcadeGame";
import { PremiereEngine, SiegeEngine } from "./featuredEngines";
import {FarmEngine, PixelEngine} from "./puzzleEngines";
vi.mock("./gameApi", () => ({
  gameApi: {
    leaderboard: async () => ({ leaders: [] }),
    personalBest: async () => ({ personal_best: 0 }),
    session: async () => ({ can_submit: false }),
    submit: vi.fn(),
  },
}));
let frames, id;
beforeEach(() => {
  frames = new Map();
  id = 0;
  vi.stubGlobal("requestAnimationFrame", (fn) => {
    frames.set(++id, fn);
    return id;
  });
  vi.stubGlobal("cancelAnimationFrame", (i) => frames.delete(i));
  vi.stubGlobal("matchMedia", () => ({ matches: false }));
  const gradient = { addColorStop: vi.fn() };
  const context = new Proxy(
    {
      createRadialGradient: () => gradient,
      createLinearGradient: () => gradient,
    },
    { get: (o, k) => (k in o ? o[k] : vi.fn()) },
  );
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(context);
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});
const step = (time) =>
  act(() => {
    const callbacks = [...frames.values()];
    frames.clear();
    callbacks.forEach((fn) => fn(time));
  });
describe("shared game runtime", () => {
  const pointerEvent=(target,type,id,x,y)=>{
    const event=new MouseEvent(type,{bubbles:true,clientX:x,clientY:y});
    Object.defineProperties(event,{pointerId:{value:id},pointerType:{value:"touch"}});
    fireEvent(target,event);
  };
  it("lets zoomed artwork pan without painting, then restores drag painting",()=>{
    const pointer=vi.spyOn(PixelEngine.prototype,"pointer");
    render(<MemoryRouter><ArcadeGame gameKey="pixel-art"/></MemoryRouter>);
    fireEvent.click(screen.getByRole("button",{name:"Play Pixel Art Puzzle"}));
    fireEvent.click(screen.getByRole("button",{name:"Zoom artwork"}));
    const pan=screen.getByRole("button",{name:"Pan zoomed artwork"});
    fireEvent.click(pan);
    const canvas=document.querySelector("canvas");
    vi.spyOn(canvas,"getBoundingClientRect").mockReturnValue({left:10,top:20,width:240,height:300});
    expect(pan).toHaveAttribute("aria-pressed","true");
    expect(canvas.style.touchAction).toBe("pan-x pan-y pinch-zoom");
    pointerEvent(canvas,"pointerdown",1,130,170);pointerEvent(canvas,"pointermove",1,170,170);pointerEvent(canvas,"pointerup",1,170,170);
    expect(pointer).not.toHaveBeenCalled();
    expect(screen.getByRole("button",{name:"Paint selected cell"})).toBeEnabled();
    fireEvent.click(pan);expect(canvas.style.touchAction).toBe("none");
    pointerEvent(canvas,"pointerdown",2,130,170);
    expect(pointer).toHaveBeenCalledWith("down",240,300);
    fireEvent.click(screen.getByRole("button",{name:"Fit artwork"}));
    expect(screen.queryByRole("button",{name:"Pan zoomed artwork"})).not.toBeInTheDocument();
  });
  it("waits for a touch tap and ignores page-scroll cancellation on tap games",()=>{
    const pointer=vi.spyOn(FarmEngine.prototype,"pointer");
    render(<MemoryRouter><ArcadeGame gameKey="farm-build"/></MemoryRouter>);
    fireEvent.click(screen.getByRole("button",{name:"Play Farm & Build"}));
    const canvas=document.querySelector("canvas");
    vi.spyOn(canvas,"getBoundingClientRect").mockReturnValue({left:10,top:20,width:240,height:300});
    pointerEvent(canvas,"pointerdown",1,130,170);expect(pointer).not.toHaveBeenCalled();
    pointerEvent(canvas,"pointercancel",1,130,210);expect(pointer).not.toHaveBeenCalled();
    pointerEvent(canvas,"pointerdown",2,130,170);pointerEvent(canvas,"pointerup",2,130,170);
    expect(pointer).toHaveBeenCalledExactlyOnceWith("down",240,300);
    expect(canvas.style.touchAction).toBe("pan-y pinch-zoom");
  });
  it("keeps an aiming gesture owned by one finger and cancels lost capture",()=>{
    const pointer=vi.spyOn(SiegeEngine.prototype,"pointer");
    render(<MemoryRouter><ArcadeGame gameKey="meteor-defender"/></MemoryRouter>);
    fireEvent.click(screen.getByRole("button",{name:"Play Meteor Defender"}));
    const canvas=document.querySelector("canvas");
    vi.spyOn(canvas,"getBoundingClientRect").mockReturnValue({left:10,top:20,width:240,height:300});
    pointerEvent(canvas,"pointerdown",1,130,170);pointerEvent(canvas,"pointerdown",2,20,40);pointerEvent(canvas,"pointerup",2,20,40);
    expect(pointer).toHaveBeenCalledExactlyOnceWith("down",240,300);
    pointerEvent(canvas,"lostpointercapture",1,130,170);
    expect(pointer).toHaveBeenLastCalledWith("cancel",240,300);
    expect(canvas.style.touchAction).toBe("none");
  });
  it("exposes continuous movement to pointer controls and stops on cancellation",()=>{
    const key=vi.spyOn(PremiereEngine.prototype,"key");
    render(<MemoryRouter><ArcadeGame gameKey="movie-rush"/></MemoryRouter>);
    fireEvent.click(screen.getByRole("button",{name:"Play Movie Rush"}));
    const left=screen.getByRole("button",{name:"← Move left"});
    pointerEvent(left,"pointerdown",4,10,10);expect(key).toHaveBeenLastCalledWith("ArrowLeft",true);
    pointerEvent(left,"pointercancel",4,10,10);expect(key).toHaveBeenLastCalledWith("ArrowLeft",false);
  });
  it("resizes backing pixels and clears held movement after orientation changes",()=>{
    let width=240, notify, player;
    const original=PremiereEngine.prototype.key;
    vi.spyOn(PremiereEngine.prototype,"key").mockImplementation(function(...args){player=this;return original.apply(this,args);});
    vi.spyOn(HTMLCanvasElement.prototype,"getBoundingClientRect").mockImplementation(()=>({left:0,top:0,width,height:width*1.25}));
    vi.stubGlobal("devicePixelRatio",2);
    vi.stubGlobal("ResizeObserver",class{constructor(callback){notify=callback;}observe(){}disconnect(){}});
    render(<MemoryRouter><ArcadeGame gameKey="movie-rush"/></MemoryRouter>);
    fireEvent.click(screen.getByRole("button",{name:"Play Movie Rush"}));
    pointerEvent(screen.getByRole("button",{name:"← Move left"}),"pointerdown",3,10,10);
    expect(player.held.has("ArrowLeft")).toBe(true);
    width=300;act(()=>notify());
    expect(document.querySelector("canvas").width).toBe(600);
    expect(document.querySelector("canvas").height).toBe(750);
    expect(player.held.size).toBe(0);
  });
  it("opens the featured campaign by default while keeping Classic selectable", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="meteor-defender" />
      </MemoryRouter>,
    );
    expect(
      screen.getByRole("region", { name: "Campaign progress" }),
    ).toBeVisible();
    expect(screen.getByText("Outer perimeter")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: /Classic Original/ }));
    expect(
      screen.queryByRole("region", { name: "Campaign progress" }),
    ).not.toBeInTheDocument();
  });
  it.each([
    ["movie-rush", PremiereEngine, "Wide-screen tray"],
    ["meteor-defender", SiegeEngine, "Amplified core"],
  ])(
    "requires a real upgrade selection before continuing %s",
    (key, Type, upgrade) => {
      const original = Type.prototype.update;
      vi.spyOn(Type.prototype, "update").mockImplementation(function (dt) {
        original.call(this, dt);
        this.complete = true;
      });
      render(
        <MemoryRouter>
          <ArcadeGame gameKey={key} />
        </MemoryRouter>,
      );
      fireEvent.click(
        screen.getByRole("button", {
          name: /^Play (Movie Rush|Meteor Defender)$/,
        }),
      );
      step(100);
      step(200);
      const next = screen.getByRole("button", { name: "Continue campaign" });
      expect(next).toBeDisabled();
      fireEvent.click(
        screen.getByRole("button", { name: new RegExp(upgrade) }),
      );
      expect(next).toBeEnabled();
      fireEvent.click(next);
      expect(
        screen.queryByRole("group", { name: "Choose your upgrade" }),
      ).not.toBeInTheDocument();
    },
  );
  it("exposes a Remix mission, spends an ability and resets it on restart", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="movie-rush" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: /Remix Premiere/ }));
    expect(screen.getByRole("region", { name: "Remix mission" })).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Play Movie Rush" }));
    fireEvent.click(
      screen.getByRole("button", { name: "Ticket magnet 3 left" }),
    );
    expect(
      screen.getByRole("button", { name: "Ticket magnet 2 left" }),
    ).toBeDisabled();
    expect(
      screen.getByRole("button", { name: /Classic Original/ }),
    ).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Restart" }));
    expect(
      screen.getByRole("button", { name: "Ticket magnet 3 left" }),
    ).toBeEnabled();
  });
  it("ends a paused Remix locally and allows switching back to Classic", async () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="movie-rush" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: /Remix Premiere/ }));
    fireEvent.click(screen.getByRole("button", { name: "Play Movie Rush" }));
    fireEvent.keyDown(document.querySelector("canvas"), { key: "e" });
    expect(
      screen.getByRole("button", { name: "Ticket magnet 2 left" }),
    ).toBeDisabled();
    fireEvent.keyDown(document.querySelector("canvas"), { key: "Escape" });
    await act(async () =>
      fireEvent.click(screen.getByRole("button", { name: "End challenge" })),
    );
    expect(screen.getByText(/Remix complete. Local run only/)).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: /Classic Original/ }));
    expect(
      screen.queryByRole("region", { name: "Remix mission" }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Play Movie Rush" }),
    ).toBeVisible();
  });
  it("cancels both focus and simulation callbacks when leaving immediately", () => {
    const { unmount } = render(
      <MemoryRouter>
        <ArcadeGame gameKey="snake" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Play Classic Snake" }));
    unmount();
    expect(frames.size).toBe(0);
  });
  it("auto-pauses a hidden document without auto-resuming on visibility", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="snake" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Play Classic Snake" }));
    step(100);
    const hidden = vi.spyOn(document, "hidden", "get").mockReturnValue(true);
    fireEvent(document, new Event("visibilitychange"));
    expect(screen.getByRole("button", { name: "Tap to Resume" })).toBeVisible();
    hidden.mockReturnValue(false);
    fireEvent(document, new Event("visibilitychange"));
    expect(screen.getByRole("button", { name: "Tap to Resume" })).toBeVisible();
  });
  it("only starts a loop after Play and cancels it on pause/unmount", () => {
    const { unmount } = render(
      <MemoryRouter>
        <ArcadeGame gameKey="snake" />
      </MemoryRouter>,
    );
    expect(frames.size).toBe(0);
    fireEvent.click(screen.getByRole("button", { name: "Play Classic Snake" }));
    step(100);
    expect(frames.size).toBeGreaterThan(0);
    fireEvent.click(screen.getByRole("button", { name: "Pause", exact: true }));
    expect(frames.size).toBe(0);
    expect(screen.getByRole("button", { name: "Tap to Resume" })).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Tap to Resume" }));
    step(200);
    unmount();
    expect(frames.size).toBe(0);
  });
  it("auto-pauses on blur and requires explicit resume", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="movie-rush" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Play Movie Rush" }));
    step(100);
    fireEvent(window, new Event("blur"));
    expect(screen.getByRole("button", { name: "Tap to Resume" })).toBeVisible();
    fireEvent(window, new Event("focus"));
    expect(screen.getByRole("button", { name: "Tap to Resume" })).toBeVisible();
    expect(frames.size).toBe(0);
  });
  it("does not intercept keys outside the playfield", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="snake" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Play Classic Snake" }));
    const outside = new KeyboardEvent("keydown", {
      key: "ArrowDown",
      bubbles: true,
      cancelable: true,
    });
    document.dispatchEvent(outside);
    expect(outside.defaultPrevented).toBe(false);
  });
  it("pauses via Escape and blocks controls until resume", () => {
    render(
      <MemoryRouter>
        <ArcadeGame gameKey="snake" />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Play Classic Snake" }));
    fireEvent.keyDown(document.querySelector("canvas"), { key: "Escape" });
    expect(
      screen.getByRole("button", { name: "Up", exact: true }),
    ).toBeDisabled();
  });
});

// @vitest-environment jsdom
import React from "react";
import {cleanup,fireEvent,render,screen,waitFor} from "@testing-library/react";
import {afterEach,describe,expect,it,vi} from "vitest";
import RoomShare from "./RoomShare";
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
describe("room share controls",()=>{
  it("copies code and link and supplies only the invite to Web Share/WhatsApp",async()=>{
    const writeText=vi.fn().mockResolvedValue(),share=vi.fn().mockResolvedValue();
    vi.stubGlobal("navigator",{clipboard:{writeText},share});
    render(<RoomShare code="ABC234" gameTitle="Chess"/>);
    fireEvent.click(screen.getByRole("button",{name:"Copy code"}));
    await waitFor(()=>expect(writeText).toHaveBeenCalledWith("ABC234"));
    fireEvent.click(screen.getByRole("button",{name:"Copy link"}));
    await waitFor(()=>expect(writeText).toHaveBeenCalledWith(`${location.origin}/games/join?code=ABC234`));
    fireEvent.click(screen.getByRole("button",{name:"Share invite"}));
    await waitFor(()=>expect(share).toHaveBeenCalledWith({title:"OTTTracker Chess",text:"Join my OTTTracker Chess game",url:`${location.origin}/games/join?code=ABC234`}));
    expect(screen.getByRole("link",{name:"WhatsApp"}).getAttribute("href")).toBe(`https://wa.me/?text=${encodeURIComponent(`Join my OTTTracker Chess game: ${location.origin}/games/join?code=ABC234`)}`);
  });
  it("provides a selectable fallback if clipboard access fails",async()=>{
    vi.stubGlobal("navigator",{clipboard:{writeText:vi.fn().mockRejectedValue(new Error("denied"))}});
    render(<RoomShare code="ABC234" gameTitle="Chess"/>);
    fireEvent.click(screen.getByRole("button",{name:"Copy link"}));
    await screen.findByText("Copy unavailable. Select and copy the link below.");
    expect(screen.getByLabelText("Room invite link")).toHaveAttribute("readonly");
  });
});

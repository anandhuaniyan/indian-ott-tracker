// @vitest-environment jsdom
import {describe,expect,it} from "vitest";
import {roomJoinPath,roomJoinURL} from "./roomLinks";
describe("code-only invites",()=>{
  it("contains no identities, tokens, passwords or game-state data",()=>{
    expect(roomJoinURL("ABC234","https://example.test")).toBe("https://example.test/games/join?code=ABC234");
    expect(roomJoinPath("ABC234")).toBe("/games/join?code=ABC234");
  });
  it.each(["", "abc234", "ABC123", "ABC234&token=x", "../foo"])("rejects malformed code %s",code=>{
    expect(()=>roomJoinPath(code)).toThrow();
  });
});

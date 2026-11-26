// @vitest-environment jsdom
import {describe,expect,it} from "vitest";
import {authDestination} from "../pages/Auth";
describe("room invite login return",()=>{
  it.each(["USER","ADMIN"])("preserves a valid code-only invite for %s",role=>{
    expect(authDestination({role},"/games/join?code=ABC234")).toBe("/games/join?code=ABC234");
  });
  it("preserves existing admin and normal-user landing rules elsewhere",()=>{
    expect(authDestination({role:"ADMIN"},"/movies/1")).toBe("/admin");
    expect(authDestination({role:"USER"},"/admin")).toBe("/");
    expect(authDestination({role:"USER"},"/movies/1")).toBe("/movies/1");
    expect(authDestination({role:"ADMIN"},"/games/join?code=ABC234&redirect=https://bad.test")).toBe("/admin");
  });
});

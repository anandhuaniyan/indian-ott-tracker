// @vitest-environment jsdom
import React from "react";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import Instagram from "./Instagram";
import App from "../app/App";
afterEach(() => {cleanup(); vi.unstubAllGlobals();});
it("renders a safe error for arbitrary callback input", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={["/admin/instagram?oauth=failed&stage=secret-token"]}><Instagram/></MemoryRouter>);
 expect(await screen.findByText("Account not connected")).toBeInTheDocument();
 expect(screen.getByRole("alert")).toHaveTextContent("Instagram authorization failed");
 expect(screen.queryByText(/secret-token/)).toBeNull();
 expect(screen.getByRole("button",{name:"Connect Instagram"})).toBeEnabled();
});
it("explains expired state without echoing request data", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={["/admin/instagram?oauth=failed&stage=state_validation"]}><Instagram/></MemoryRouter>);
 expect(screen.getByRole("alert")).toHaveTextContent("admin session changed");
 await screen.findByText("Account not connected");
});

it("the application resolves the Instagram deep link", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={["/admin/instagram?oauth=failed"]}><App/></MemoryRouter>);
 expect(await screen.findByRole("heading",{name:"Instagram connection"})).toBeInTheDocument();
 expect(screen.queryByText("Page not found")).toBeNull();
 await screen.findByText("Account not connected");
});

it.each(["__proto__", "proto", "**proto**", "constructor", "toString", "unknown", "", "<script>synthetic</script>"])("handles unexpected stage %s safely", async stage => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={[`/admin/instagram?oauth=failed&stage=${encodeURIComponent(stage)}`]}><Instagram/></MemoryRouter>);
 expect(screen.getByRole("alert")).toHaveTextContent("Instagram authorization failed. Please retry.");
 await screen.findByText("Account not connected");
});
it.each([
 ["access_denied", "Authorization was cancelled."],
 ["insufficient_permissions", "Required account permissions were not granted."],
 ["state_validation", "Authorization expired or your admin session changed."],
 ["token_expired", "The Meta token is invalid or expired."],
])("explains OAuth failure %s", async (stage, message) => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={[`/admin/instagram?oauth=failed&stage=${stage}`]}><Instagram/></MemoryRouter>);
 expect(screen.getByRole("alert")).toHaveTextContent(message);
 await screen.findByText("Account not connected");
});
it("confirms success only when authenticated status reports a live connection", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:true,expires_at:"2027-01-01T00:00:00Z"})}));
 render(<MemoryRouter initialEntries={["/admin/instagram?oauth=connected"]}><Instagram/></MemoryRouter>);
 expect(await screen.findByText("Instagram authorization completed.")).toBeInTheDocument();
 expect(screen.queryByRole("alert")).toBeNull();
});
it("does not trust an OAuth success query without a connection", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,status:200,json:async()=>({connected:false})}));
 render(<MemoryRouter initialEntries={["/admin/instagram?oauth=connected"]}><Instagram/></MemoryRouter>);
 await screen.findByText("Account not connected");
 expect(screen.queryByText("Instagram authorization completed.")).toBeNull();
});
it("redirects an unauthorized visitor to admin login", async () => {
 vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:false,status:401}));
 render(<MemoryRouter initialEntries={["/admin/instagram"]}><App/></MemoryRouter>);
 await screen.findByRole("heading",{name:"Welcome back"});
 expect(screen.queryByRole("button",{name:"Connect Instagram"})).toBeNull();
});

// @vitest-environment jsdom
import React from "react";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, expect, it } from "vitest";
import { Login } from "./Admin";

afterEach(cleanup);

it("redirects the legacy admin login to account login without a runtime error", async () => {
  render(<MemoryRouter initialEntries={["/admin/login"]}>
    <Routes>
      <Route path="/admin/login" element={<Login />} />
      <Route path="/login" element={<p>Account login</p>} />
    </Routes>
  </MemoryRouter>);
  expect(await screen.findByText("Account login")).toBeInTheDocument();
});

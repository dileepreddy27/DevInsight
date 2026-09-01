import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import React from "react";
import { Dashboard } from "./Dashboard";

vi.stubGlobal("fetch", vi.fn(() => new Promise(() => undefined)));
describe("Dashboard", () => { it("states the static-analysis trust boundary", () => { render(<Dashboard/>); expect(screen.getByText(/without running analyzed code/i)).toBeTruthy(); }); });

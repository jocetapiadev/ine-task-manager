import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "./App";

beforeEach(() => {
  global.fetch = vi.fn(() =>
    Promise.resolve({
      ok: true,
      json: () => Promise.resolve([]),
    })
  );
});

describe("App ENE Task Manager", () => {
  it("renderiza el título principal y el formulario de nueva tarea", () => {
    render(<App />);
    expect(screen.getByText(/Gestor de Tareas · Ocupación y Desempleo ENE/i)).toBeTruthy();
    expect(screen.getByPlaceholderText(/Título/i)).toBeTruthy();
  });
});

import { describe, expect, it } from "vitest";
import { sanitizeThreadId } from "./session";

describe("sessão de gateway", () => {
  it("preserva a identidade válida após retomada", () => {
    expect(sanitizeThreadId("resume_Thread-1")).toBe("resume_Thread-1");
    expect(sanitizeThreadId("a".repeat(64))).toBe("a".repeat(64));
  });

  it.each([null, undefined, "", " spaces", "a".repeat(65), "a/b", "id\r\nX-Test: injected"])(
    "rejeita identidade inválida: %s",
    (value) => expect(sanitizeThreadId(value)).toBeNull(),
  );
});

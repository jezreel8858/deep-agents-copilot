import { afterEach, describe, expect, it, vi } from "vitest";
import { sendInteraction } from "./interactions";
import { jaFoiTratado, marcarComoTratado } from "./respondedRequests";

afterEach(() => vi.unstubAllGlobals());

describe("contrato de resposta ao gateway", () => {
  it("preserva endpoints, IDs codificados e payloads", async () => {
    const fetch = vi.fn(async () => new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetch);
    await expect(sendInteraction("a/b", {
      kind: "ask-user", answer: "1", wasFreeform: false,
    })).resolves.toBe(true);
    await expect(sendInteraction("elic", {
      kind: "elicitation", action: "accept", content: { escolha: "A" },
    })).resolves.toBe(true);
    await expect(sendInteraction("elic", {
      kind: "elicitation", action: "cancel",
    })).resolves.toBe(true);
    await expect(sendInteraction("write", {
      kind: "file-edit", action: "approve",
    })).resolves.toBe(true);
    expect(fetch.mock.calls).toEqual([
      ["/api/ask-user/a%2Fb", post({ answer: "1", was_freeform: false })],
      ["/api/elicitation/elic", post({ action: "accept", content: { escolha: "A" } })],
      ["/api/elicitation/elic", post({ action: "cancel", content: null })],
      ["/api/file-edit/write", post({ action: "approve" })],
    ]);
  });

  it("expõe falhas e permite uma nova tentativa explícita", async () => {
    const fetch = vi.fn().mockResolvedValueOnce(new Response(null, { status: 404 }))
      .mockRejectedValueOnce(new TypeError("connection closed"))
      .mockResolvedValueOnce(new Response(null, { status: 200 }));
    vi.stubGlobal("fetch", fetch);
    const decision = { kind: "file-edit", action: "reject" } as const;
    await expect(sendInteraction("request", decision)).resolves.toBe(false);
    await expect(sendInteraction("request", decision)).resolves.toBe(false);
    await expect(sendInteraction("request", decision)).resolves.toBe(true);
    expect(fetch).toHaveBeenCalledTimes(3);
  });

  it("respeita cancelamento antes e durante o envio", async () => {
    const fetch = vi.fn(async (_url: string, init: RequestInit) => {
      await new Promise<void>((_resolve, reject) =>
        init.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError"))),
      );
      return new Response();
    });
    vi.stubGlobal("fetch", fetch);
    const controller = new AbortController();
    const decision = { kind: "elicitation", action: "decline" } as const;
    const sent = sendInteraction("cancel", decision, controller.signal);
    controller.abort();
    await expect(sent).resolves.toBe(false);
    await expect(sendInteraction("cancel", decision, controller.signal)).resolves.toBe(false);
    expect(fetch).toHaveBeenCalledTimes(1);
  });

  it("reconhece um evento repetido após recarregar o consumidor", async () => {
    const storage = new Map<string, string>();
    vi.stubGlobal("window", { localStorage: {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => storage.set(key, value),
    } });
    expect(jaFoiTratado("confirm")).toBe(false);
    marcarComoTratado("confirm");
    vi.resetModules();
    const resumed = await import("./respondedRequests");
    expect(resumed.jaFoiTratado("confirm")).toBe(true);
    expect(resumed.jaFoiTratado("new-request")).toBe(false);
  });
});

function post(body: object) {
  return { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
}

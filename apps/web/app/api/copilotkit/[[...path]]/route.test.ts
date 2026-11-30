import { beforeEach, describe, expect, it, vi } from "vitest";
import type { NextRequest } from "next/server";

const mocks = vi.hoisted(() => ({
  agent: vi.fn(),
  handler: vi.fn<(request: Request) => Promise<Response>>(),
}));

vi.mock("@ag-ui/client", () => ({
  HttpAgent: class { constructor(options: object) { mocks.agent(options); } },
}));
vi.mock("@copilotkit/runtime/v2", () => ({
  CopilotRuntime: class {},
  createCopilotRuntimeHandler: () => mocks.handler,
}));
vi.mock("../../../../lib/env", () => ({
  getEnv: () => ({ GATEWAY_BASE_URL: "http://gateway.test", GATEWAY_API_KEY: "fixture-key" }),
}));
import { POST } from "./route";

beforeEach(() => vi.clearAllMocks());

function request(threadId: string, signal?: AbortSignal): NextRequest {
  return new Request("http://ui.test/api/copilotkit/agent/default/run", {
    method: "POST",
    headers: { "X-Thread-Id": threadId },
    signal,
  }) as NextRequest;
}

describe("proxy de streaming e sessão", () => {
  it("mantém o thread válido ao retomar e omite identidade inválida", async () => {
    mocks.handler.mockImplementation(async () => new Response());
    await POST(request("resume-1"));
    await POST(request("resume-1"));
    await POST(request("bad/thread"));
    expect(mocks.agent.mock.calls.map(([options]) => options)).toEqual([
      { url: "http://gateway.test/v2/agent", headers: { Authorization: "Bearer fixture-key", "X-Thread-Id": "resume-1" } },
      { url: "http://gateway.test/v2/agent", headers: { Authorization: "Bearer fixture-key", "X-Thread-Id": "resume-1" } },
      { url: "http://gateway.test/v2/agent", headers: { Authorization: "Bearer fixture-key" } },
    ]);
  });

  it("preserva o corpo SSE e a interrupção do consumidor", async () => {
    const encoder = new TextEncoder();
    const cancel = vi.fn();
    const stream = new ReadableStream<Uint8Array>({
      start(controller) { controller.enqueue(encoder.encode("data: {\"type\":\"RUN_STARTED\"}\n\n")); },
      cancel,
    });
    mocks.handler.mockImplementation(async () => new Response(stream, {
      headers: { "Content-Type": "text/event-stream" },
    }));
    const controller = new AbortController();
    const incoming = request("stream", controller.signal);
    const response = await POST(incoming);
    const reader = response.body!.getReader();
    expect(response.headers.get("Content-Type")).toBe("text/event-stream");
    expect(new TextDecoder().decode((await reader.read()).value)).toMatch(/RUN_STARTED/);
    controller.abort();
    expect(mocks.handler).toHaveBeenCalledWith(incoming);
    expect(incoming.signal.aborted).toBe(true);
    await reader.cancel();
    expect(cancel).toHaveBeenCalledOnce();
  });

  it("preserva erro HTTP retornado pelo transporte", async () => {
    mocks.handler.mockImplementation(async () => new Response("unavailable", { status: 503 }));
    const response = await POST(request("error"));
    expect(response.status).toBe(503);
    expect(await response.text()).toBe("unavailable");
  });
});

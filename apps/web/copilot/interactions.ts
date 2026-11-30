type Interaction =
  | { kind: "ask-user"; answer: string; wasFreeform: boolean }
  | { kind: "elicitation"; action: "accept" | "decline" | "cancel"; content?: Record<string, unknown> }
  | { kind: "file-edit"; action: "approve" | "reject" };

export async function sendInteraction(
  requestId: string,
  interaction: Interaction,
  signal?: AbortSignal,
): Promise<boolean> {
  if (signal?.aborted) return false;
  const body = interaction.kind === "ask-user"
    ? { answer: interaction.answer, was_freeform: interaction.wasFreeform }
    : interaction.kind === "elicitation"
      ? { action: interaction.action, content: interaction.content ?? null }
      : { action: interaction.action };
  try {
    const response = await fetch(`/api/${interaction.kind}/${encodeURIComponent(requestId)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      ...(signal ? { signal } : {}),
    });
    return response.ok;
  } catch {
    return false;
  }
}

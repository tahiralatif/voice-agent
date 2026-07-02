const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function healthCheck(): Promise<{ status: string }> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return res.json();
}

export async function chat(message: string): Promise<string> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || `Chat failed: ${res.status}`);
  }
  const data = await res.json();
  return data.response;
}

export async function speak(text: string): Promise<Blob> {
  const res = await fetch(`${API_BASE}/speak`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error(`TTS failed: ${res.status}`);
  return res.blob();
}

export async function voicePipeline(
  audioBlob: Blob,
  filename: string = "recording.wav"
): Promise<Blob> {
  const form = new FormData();
  form.append("audio", audioBlob, filename);
  const res = await fetch(`${API_BASE}/voice`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(`Voice pipeline failed: ${res.status}`);
  return res.blob();
}

export async function transcribe(audioBlob: Blob): Promise<string> {
  const form = new FormData();
  form.append("audio", audioBlob, "recording.wav");
  const res = await fetch(`${API_BASE}/transcribe`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(`Transcription failed: ${res.status}`);
  const data = await res.json();
  return data.transcript;
}

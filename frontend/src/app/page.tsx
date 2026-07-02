"use client";

import { useState, useRef, useCallback, useEffect } from "react";
import { chat, speak, voicePipeline, healthCheck } from "@/lib/api";

type Message = {
  role: "user" | "assistant";
  content: string;
};

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [recording, setRecording] = useState(false);
  const [backendStatus, setBackendStatus] = useState<
    "checking" | "online" | "offline"
  >("checking");
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const audioChunks = useRef<Blob[]>([]);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () =>
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });

  useEffect(() => {
    healthCheck()
      .then(() => setBackendStatus("online"))
      .catch(() => setBackendStatus("offline"));
  }, []);

  const addMessage = useCallback((msg: Message) => {
    setMessages((prev) => [...prev, msg]);
    setTimeout(scrollToBottom, 50);
  }, []);

  const handleChat = async () => {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    addMessage({ role: "user", content: text });
    setLoading(true);
    try {
      const response = await chat(text);
      addMessage({ role: "assistant", content: response });
    } catch (e: unknown) {
      addMessage({
        role: "assistant",
        content: `Error: ${e instanceof Error ? e.message : "Request failed"}`,
      });
    } finally {
      setLoading(false);
    }
  };

  const playAudio = useCallback(async (blob: Blob) => {
    const url = URL.createObjectURL(blob);
    const audio = new Audio(url);
    await audio.play();
    URL.revokeObjectURL(url);
  }, []);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioChunks.current = [];
      const recorder = new MediaRecorder(stream);
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunks.current.push(e.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(audioChunks.current, { type: "audio/webm" });
        if (blob.size < 1000) return;
        addMessage({ role: "user", content: "🎤 Voice recording sent" });
        setLoading(true);
        try {
          const audioBlob = await voicePipeline(blob);
          await playAudio(audioBlob);
          addMessage({
            role: "assistant",
            content: "✅ Voice response received and played",
          });
        } catch {
          addMessage({
            role: "assistant",
            content: "Error: Voice pipeline failed",
          });
        } finally {
          setLoading(false);
        }
      };
      mediaRecorder.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      addMessage({
        role: "assistant",
        content: "Error: Microphone access denied",
      });
    }
  };

  const stopRecording = () => {
    mediaRecorder.current?.stop();
    setRecording(false);
  };

  const speakMessage = async (text: string) => {
    setLoading(true);
    try {
      const blob = await speak(text);
      await playAudio(blob);
    } catch {
      addMessage({
        role: "assistant",
        content: "Error: TTS failed",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen max-w-2xl mx-auto p-4">
      <header className="flex items-center justify-between mb-4 pb-3 border-b border-zinc-800">
        <div>
          <h1 className="text-lg font-semibold">Voice Agent</h1>
          <p className="text-xs text-zinc-500">AI Sales Agent</p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span
            className={`inline-block w-2 h-2 rounded-full ${
              backendStatus === "online"
                ? "bg-green-500"
                : backendStatus === "offline"
                  ? "bg-red-500"
                  : "bg-yellow-500 animate-pulse"
            }`}
          />
          <span className="text-zinc-400">
            {backendStatus === "online"
              ? "Connected"
              : backendStatus === "offline"
                ? "Offline"
                : "Connecting..."}
          </span>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto space-y-3 mb-4 scroll-smooth">
        {messages.length === 0 && (
          <div className="text-center text-zinc-600 mt-20">
            <p className="text-4xl mb-2">🎧</p>
            <p className="text-sm">Type a message or record your voice</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                msg.role === "user"
                  ? "bg-blue-600 text-white rounded-br-md"
                  : "bg-zinc-800 text-zinc-200 rounded-bl-md"
              }`}
            >
              <div className="whitespace-pre-wrap break-words">
                {msg.content}
              </div>
              {msg.role === "assistant" && msg.content.length > 20 && (
                <button
                  onClick={() => speakMessage(msg.content)}
                  className="mt-1.5 text-xs text-zinc-500 hover:text-zinc-300 transition"
                >
                  🔊 Speak
                </button>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-zinc-800 rounded-2xl rounded-bl-md px-4 py-2.5 text-sm text-zinc-400">
              <span className="animate-pulse">Thinking...</span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      <div className="flex items-center gap-2 border-t border-zinc-800 pt-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleChat()}
          placeholder="Type your message..."
          disabled={loading}
          className="flex-1 bg-zinc-800 text-zinc-200 rounded-full px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-blue-500 placeholder-zinc-500 disabled:opacity-50"
        />
        <button
          onClick={handleChat}
          disabled={!input.trim() || loading}
          className="bg-blue-600 hover:bg-blue-700 disabled:bg-zinc-700 disabled:text-zinc-500 text-white rounded-full px-4 py-2.5 text-sm font-medium transition"
        >
          Send
        </button>
        <button
          onMouseDown={startRecording}
          onMouseUp={stopRecording}
          onMouseLeave={recording ? stopRecording : undefined}
          className={`rounded-full p-2.5 transition ${
            recording
              ? "bg-red-600 text-white animate-pulse"
              : "bg-zinc-800 text-zinc-400 hover:text-zinc-200 hover:bg-zinc-700"
          }`}
          title={recording ? "Release to stop" : "Hold to record"}
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="currentColor"
            className="w-5 h-5"
          >
            <path d="M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
            <path d="M19 10a1 1 0 0 0-2 0 5 5 0 0 1-10 0 1 1 0 0 0-2 0 7 7 0 0 0 6 6.93V20H8a1 1 0 1 0 0 2h8a1 1 0 1 0 0-2h-3v-3.07A7 7 0 0 0 19 10Z" />
          </svg>
        </button>
      </div>
    </div>
  );
}

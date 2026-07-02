"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import MessageBubble from "@/components/MessageBubble";
import VoiceButton from "@/components/VoiceButton";
import { voicePipeline, transcribe } from "@/lib/api";

type Message = {
  role: "user" | "assistant";
  content: string;
};

export default function VoicePage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  const scroll = () =>
    endRef.current?.scrollIntoView({ behavior: "smooth" });

  useEffect(scroll, [messages]);

  const addMessage = useCallback((msg: Message) => {
    setMessages((prev) => [...prev, msg]);
  }, []);

  const playAudio = useCallback(async (blob: Blob) => {
    const url = URL.createObjectURL(blob);
    const audio = new Audio(url);
    await audio.play();
    URL.revokeObjectURL(url);
  }, []);

  const handleRecording = async (blob: Blob) => {
    addMessage({ role: "user", content: "🎤 Voice recording sent" });
    setLoading(true);
    try {
      const [transcript, audioBlob] = await Promise.all([
        transcribe(blob),
        voicePipeline(blob),
      ]);
      addMessage({ role: "assistant", content: `You said: "${transcript}"` });
      await playAudio(audioBlob);
      addMessage({
        role: "assistant",
        content: "🔊 Voice response played",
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

  return (
    <div className="flex flex-col flex-1 max-w-2xl mx-auto w-full p-4">
      <div className="flex-1 overflow-y-auto space-y-3 mb-4">
        {messages.length === 0 && (
          <div className="text-center text-zinc-600 mt-20">
            <p className="text-4xl mb-2">🎤</p>
            <p className="text-sm">
              Hold the mic button to record your voice
            </p>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble key={i} role={msg.role} content={msg.content} />
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-zinc-800 rounded-2xl rounded-bl-md px-4 py-2.5 text-sm text-zinc-400">
              <span className="animate-pulse">Processing voice...</span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="flex justify-center border-t border-zinc-800 pt-4">
        <VoiceButton
          onRecordingComplete={handleRecording}
          disabled={loading}
        />
      </div>
    </div>
  );
}

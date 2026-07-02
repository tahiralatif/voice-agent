"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import MessageBubble from "@/components/MessageBubble";
import ChatInput from "@/components/ChatInput";
import { chat, speak } from "@/lib/api";

type Message = {
  role: "user" | "assistant";
  content: string;
};

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  const scroll = () =>
    endRef.current?.scrollIntoView({ behavior: "smooth" });

  useEffect(scroll, [messages]);

  const addMessage = useCallback((msg: Message) => {
    setMessages((prev) => [...prev, msg]);
  }, []);

  const handleSend = async (text: string) => {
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

  const handleSpeak = async (text: string) => {
    setLoading(true);
    try {
      const blob = await speak(text);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      await audio.play();
      URL.revokeObjectURL(url);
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
    <div className="flex flex-col flex-1 max-w-2xl mx-auto w-full p-4">
      <div className="flex-1 overflow-y-auto space-y-3 mb-4">
        {messages.length === 0 && (
          <div className="text-center text-zinc-600 mt-20">
            <p className="text-4xl mb-2">💬</p>
            <p className="text-sm">
              Ask me anything about our products or services
            </p>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble
            key={i}
            role={msg.role}
            content={msg.content}
            onSpeak={
              msg.role === "assistant"
                ? () => handleSpeak(msg.content)
                : undefined
            }
          />
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-zinc-800 rounded-2xl rounded-bl-md px-4 py-2.5 text-sm text-zinc-400">
              <span className="animate-pulse">Thinking...</span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <ChatInput onSend={handleSend} disabled={loading} />
    </div>
  );
}

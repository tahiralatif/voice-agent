"use client";

type Props = {
  role: "user" | "assistant";
  content: string;
  onSpeak?: () => void;
};

export default function MessageBubble({ role, content, onSpeak }: Props) {
  return (
    <div
      className={`flex ${role === "user" ? "justify-end" : "justify-start"}`}
    >
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
          role === "user"
            ? "bg-blue-600 text-white rounded-br-md"
            : "bg-zinc-800 text-zinc-200 rounded-bl-md"
        }`}
      >
        <div className="whitespace-pre-wrap break-words">{content}</div>
        {role === "assistant" && content.length > 20 && onSpeak && (
          <button
            onClick={onSpeak}
            className="mt-1.5 text-xs text-zinc-500 hover:text-zinc-300 transition"
          >
            🔊 Speak
          </button>
        )}
      </div>
    </div>
  );
}

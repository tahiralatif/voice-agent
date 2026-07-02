"use client";

import Link from "next/link";

export default function Home() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-6">
      <div className="text-center max-w-lg">
        <div className="text-5xl mb-4">🎧</div>
        <h1 className="text-3xl font-semibold text-zinc-100 mb-2">
          Voice Agent
        </h1>
        <p className="text-zinc-500 text-sm mb-10">
          AI-powered sales assistant. Chat or speak with your customers and
          manage leads effortlessly.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 w-full max-w-lg">
        <Link
          href="/chat"
          className="flex flex-col items-center gap-2 rounded-2xl border border-zinc-800 bg-zinc-900 px-6 py-8 transition hover:border-zinc-700 hover:bg-zinc-800"
        >
          <span className="text-3xl">💬</span>
          <span className="text-sm font-medium text-zinc-200">Chat Agent</span>
          <span className="text-xs text-zinc-500 text-center">
            Type messages and get AI responses
          </span>
        </Link>

        <Link
          href="/voice"
          className="flex flex-col items-center gap-2 rounded-2xl border border-zinc-800 bg-zinc-900 px-6 py-8 transition hover:border-zinc-700 hover:bg-zinc-800"
        >
          <span className="text-3xl">🎤</span>
          <span className="text-sm font-medium text-zinc-200">
            Voice Agent
          </span>
          <span className="text-xs text-zinc-500 text-center">
            Record your voice and get spoken responses
          </span>
        </Link>
      </div>
    </div>
  );
}

"use client";

import { useRef, useState } from "react";

type Props = {
  onRecordingComplete: (blob: Blob) => void;
  disabled?: boolean;
};

export default function VoiceButton({
  onRecordingComplete,
  disabled,
}: Props) {
  const [recording, setRecording] = useState(false);
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const chunks = useRef<Blob[]>([]);

  const start = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      chunks.current = [];
      const recorder = new MediaRecorder(stream);
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.current.push(e.data);
      };
      recorder.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunks.current, { type: "audio/webm" });
        if (blob.size >= 1000) onRecordingComplete(blob);
      };
      mediaRecorder.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      setRecording(false);
    }
  };

  const stop = () => {
    mediaRecorder.current?.stop();
    setRecording(false);
  };

  return (
    <button
      onMouseDown={start}
      onMouseUp={stop}
      onMouseLeave={recording ? stop : undefined}
      disabled={disabled}
      className={`rounded-full p-3 transition ${
        recording
          ? "bg-red-600 text-white animate-pulse"
          : disabled
            ? "bg-zinc-800 text-zinc-600 cursor-not-allowed"
            : "bg-zinc-800 text-zinc-400 hover:text-zinc-200 hover:bg-zinc-700"
      }`}
      title={recording ? "Release to stop" : "Hold to record"}
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="currentColor"
        className="w-6 h-6"
      >
        <path d="M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
        <path d="M19 10a1 1 0 0 0-2 0 5 5 0 0 1-10 0 1 1 0 0 0-2 0 7 7 0 0 0 6 6.93V20H8a1 1 0 1 0 0 2h8a1 1 0 1 0 0-2h-3v-3.07A7 7 0 0 0 19 10Z" />
      </svg>
    </button>
  );
}

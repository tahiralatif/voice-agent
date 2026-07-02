"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { healthCheck } from "@/lib/api";

export default function Navbar() {
  const pathname = usePathname();
  const [status, setStatus] = useState<"checking" | "online" | "offline">(
    "checking"
  );

  useEffect(() => {
    healthCheck()
      .then(() => setStatus("online"))
      .catch(() => setStatus("offline"));
  }, []);

  const links = [
    { href: "/", label: "Home" },
    { href: "/chat", label: "Chat" },
    { href: "/voice", label: "Voice" },
  ];

  return (
    <nav className="flex items-center justify-between px-6 py-3 border-b border-zinc-800 bg-zinc-950">
      <div className="flex items-center gap-6">
        <Link href="/" className="text-sm font-semibold text-zinc-100">
          Voice Agent
        </Link>
        <div className="flex gap-4">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`text-sm transition ${
                pathname === link.href
                  ? "text-blue-400"
                  : "text-zinc-500 hover:text-zinc-300"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      </div>
      <div className="flex items-center gap-2 text-xs">
        <span
          className={`inline-block w-2 h-2 rounded-full ${
            status === "online"
              ? "bg-green-500"
              : status === "offline"
                ? "bg-red-500"
                : "bg-yellow-500 animate-pulse"
          }`}
        />
        <span className="text-zinc-500">
          {status === "online"
            ? "Connected"
            : status === "offline"
              ? "Offline"
              : "Connecting..."}
        </span>
      </div>
    </nav>
  );
}

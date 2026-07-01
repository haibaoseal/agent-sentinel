import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Agent Sentinel",
  description: "Governance runtime for AI Agent tool calls",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

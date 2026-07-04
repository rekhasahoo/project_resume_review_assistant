import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Resume Review Assistant",
  description: "AI-powered resume screening against job descriptions",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

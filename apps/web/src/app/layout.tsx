import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "OMNEX | Smarter Signals. Better Decisions.",
  description: "OMNEX options intelligence and swing-trading research foundation.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

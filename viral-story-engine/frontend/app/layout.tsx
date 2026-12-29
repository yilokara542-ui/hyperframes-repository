import type { Metadata } from "next";
import { Shell } from "@/components/app";
import "./globals.css";

export const metadata: Metadata = { title: "Viral Story Engine", description: "Animierte Kurzgeschichten für TikTok produzieren" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="de"><body><Shell>{children}</Shell></body></html>;
}

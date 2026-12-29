"use client";
// Bausteine nach dem Muster von shadcn/ui: Radix-Grundlagen, Varianten mit cva, Klassen mit cn.
import { cva, type VariantProps } from "class-variance-authority";
import { clsx, type ClassValue } from "clsx";
import { LoaderCircle, X } from "lucide-react";
import { Dialog as D, Switch as S } from "radix-ui";
import { useEffect, useId, useState, type ComponentProps, type ReactNode } from "react";
import { twMerge } from "tailwind-merge";

export const cn = (...c: ClassValue[]) => twMerge(clsx(c));

const button = cva("inline-flex shrink-0 items-center justify-center gap-2 rounded-md font-medium whitespace-nowrap transition-colors disabled:opacity-45 [&_svg]:size-4 [&_svg]:shrink-0", {
  variants: {
    variant: { primary: "bg-signal text-white hover:bg-signal-2", dark: "bg-pine text-white hover:bg-pine-2", outline: "border border-line bg-paper hover:bg-desk", ghost: "hover:bg-desk", danger: "border border-line bg-paper text-bad hover:bg-bad hover:text-white" },
    size: { md: "h-10 px-4", sm: "h-8 px-3 text-sm", icon: "size-9" },
  },
  defaultVariants: { variant: "outline", size: "md" },
});
export function Button({ variant, size, className, busy, children, disabled, ...p }: ComponentProps<"button"> & VariantProps<typeof button> & { busy?: boolean }) {
  return <button type="button" className={cn(button({ variant, size }), className)} disabled={disabled || busy} {...p}>{busy && <LoaderCircle className="animate-spin" />}{children}</button>;
}
export const buttonClass = button;

export const Card = ({ className, ...p }: ComponentProps<"section">) => <section className={cn("min-w-0 rounded-lg border bg-paper p-5", className)} {...p} />;
export const CardTitle = ({ children, side }: { children: ReactNode; side?: ReactNode }) => <div className="mb-3 flex flex-wrap items-center justify-between gap-2"><h2 className="text-lg font-semibold">{children}</h2>{side}</div>;

const field = "w-full min-w-0 rounded-md border bg-paper px-3 text-[15px] placeholder:text-soft/70 disabled:bg-desk";
export const Input = ({ className, ...p }: ComponentProps<"input">) => <input className={cn(field, "h-10", className)} {...p} />;
export const Textarea = ({ className, ...p }: ComponentProps<"textarea">) => <textarea className={cn(field, "min-h-20 py-2 field-sizing-content", className)} {...p} />;
export const Select = ({ options, className, ...p }: ComponentProps<"select"> & { options: Record<string, string> | [string, string][] }) => (
  <select className={cn(field, "h-10", className)} {...p}>{(Array.isArray(options) ? options : Object.entries(options)).map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
);
export function Field({ label, hint, children, className }: { label: string; hint?: ReactNode; children: ReactNode; className?: string }) {
  return <label className={cn("block min-w-0", className)}><span className="mb-1 block text-sm font-medium">{label}</span>{children}{hint && <span className="mt-1 block text-sm text-soft">{hint}</span>}</label>;
}
export function Switch({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  const id = useId();
  return <div className="flex items-center justify-between gap-3 py-1"><label htmlFor={id} className="text-[15px]">{label}</label>
    <S.Root id={id} checked={checked} onCheckedChange={onChange} className="h-6 w-11 shrink-0 rounded-full bg-line p-0.5 transition-colors data-[state=checked]:bg-pine"><S.Thumb className="block size-5 rounded-full bg-white shadow transition-transform data-[state=checked]:translate-x-5" /></S.Root></div>;
}
/** Regler: zeigt den Wert sofort, speichert erst beim Loslassen. */
export function Range({ label, value, show, onCommit, ...p }: Omit<ComponentProps<"input">, "value"> & { label: string; value: number; show: (v: number) => string; onCommit: (v: number) => void }) {
  const [v, setV] = useState(value);
  useEffect(() => setV(value), [value]);
  const commit = () => v !== value && onCommit(v);
  return <label className="block"><span className="flex justify-between text-sm font-medium"><span>{label}</span><span className="tabular-nums text-soft">{show(v)}</span></span><input type="range" value={v} onChange={(e) => setV(+e.target.value)} onPointerUp={commit} onKeyUp={commit} onBlur={commit} className="mt-1 h-6 w-full accent-pine" {...p} /></label>;
}
export function Chips({ label, options, value, onChange }: { label: string; options: Record<string, string>; value: string[]; onChange: (v: string[]) => void }) {
  return <fieldset><legend className="mb-1 text-sm font-medium">{label}</legend><div className="flex flex-wrap gap-1.5">{Object.entries(options).map(([k, l]) => { const on = value.includes(k); return <button key={k} type="button" aria-pressed={on} onClick={() => onChange(on ? value.filter((x) => x !== k) : [...value, k])} className={cn("rounded-full border px-2.5 py-1 text-sm", on ? "border-pine bg-pine text-white" : "bg-paper hover:bg-desk")}>{l}</button>; })}</div></fieldset>;
}
export function Choice<T extends string | number>({ label, options, value, onChange }: { label: string; options: [T, string][]; value: T; onChange: (v: T) => void }) {
  return <fieldset className="min-w-0"><legend className="mb-1.5 text-sm font-medium">{label}</legend><div className="flex flex-wrap gap-1.5">{options.map(([v, l]) => <button key={v} type="button" aria-pressed={v === value} onClick={() => onChange(v)} className={cn("h-10 rounded-md border px-3.5", v === value ? "border-pine bg-pine text-white" : "bg-paper hover:bg-desk")}>{l}</button>)}</div></fieldset>;
}

const TONES = { neutral: "bg-desk text-soft", good: "bg-[#dff0e6] text-good", warn: "bg-[#faeccd] text-warn", bad: "bg-[#fbe3e0] text-bad", dark: "bg-mint text-pine" };
export const Badge = ({ tone = "neutral", className, ...p }: ComponentProps<"span"> & { tone?: keyof typeof TONES }) => <span className={cn("inline-flex items-center gap-1 rounded px-2 py-0.5 text-sm font-medium whitespace-nowrap", TONES[tone], className)} {...p} />;
export const Notice = ({ tone = "warn", children, className }: { tone?: keyof typeof TONES; children: ReactNode; className?: string }) => <div className={cn("rounded-md px-4 py-3", TONES[tone], className)}>{children}</div>;
export const Progress = ({ value }: { value: number }) => <div role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} className="h-2 overflow-hidden rounded-full bg-line"><div className="h-full rounded-full bg-signal transition-[width] duration-500" style={{ width: `${Math.max(2, value)}%` }} /></div>;
export const Spinner = () => <div className="flex items-center gap-2 py-10 text-soft" role="status"><LoaderCircle className="size-5 animate-spin" />Wird geladen</div>;
export const Empty = ({ title, children }: { title: string; children?: ReactNode }) => <div className="rounded-lg border border-dashed bg-paper px-6 py-10 text-center"><p className="text-lg font-semibold">{title}</p><div className="mx-auto mt-1 max-w-prose text-soft">{children}</div></div>;
export const Head = ({ title, text, children }: { title: string; text?: ReactNode; children?: ReactNode }) => <header className="mb-6 flex flex-wrap items-end justify-between gap-3"><div className="min-w-0"><h1 className="text-3xl leading-tight font-semibold">{title}</h1>{text && <p className="mt-1 max-w-2xl text-soft">{text}</p>}</div><div className="flex flex-wrap gap-2">{children}</div></header>;

export function Dialog({ open, onClose, title, text, children, wide }: { open: boolean; onClose: () => void; title: string; text?: string; children: ReactNode; wide?: boolean }) {
  return <D.Root open={open} onOpenChange={(o) => !o && onClose()}><D.Portal><D.Overlay className="fixed inset-0 z-40 bg-ink/50" />
    <D.Content className={cn("fixed top-1/2 left-1/2 z-50 max-h-[90dvh] w-[calc(100vw-2rem)] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-lg bg-paper p-6 shadow-xl", wide ? "max-w-3xl" : "max-w-md")}>
      <div className="mb-3 flex items-start justify-between gap-4"><D.Title className="text-xl font-semibold">{title}</D.Title><D.Close aria-label="Schließen" className="rounded p-1 hover:bg-desk"><X className="size-5" /></D.Close></div>
      <D.Description className={text ? "mb-4 text-soft" : "sr-only"}>{text ?? title}</D.Description>{children}
    </D.Content></D.Portal></D.Root>;
}

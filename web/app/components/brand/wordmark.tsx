import { cn } from "@/lib/utils";

export function Wordmark({ className }: { className?: string }) {
  return (
    <span className={cn("inline-flex items-center gap-2 text-[#7d8991]", className)}>
      <span
        aria-hidden
        className="grid size-8 place-items-center rounded-full bg-[#32c6d2] text-sm font-semibold text-white"
      >
        v
      </span>
      <span className="text-[26px] leading-none font-light tracking-tight">
        vet<span className="text-primary">lab</span>
      </span>
    </span>
  );
}

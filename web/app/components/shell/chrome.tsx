import { ReactNode } from "react";
import { cn } from "@/lib/utils";

export const pageTitleClass = "text-[28px] leading-snug font-light text-foreground";
export const panelClass = "flex max-w-xl flex-col gap-4 rounded-md border bg-card p-5";
export const fieldLabelClass = "text-sm font-normal text-muted-foreground";
export const selectClass =
  "h-9 rounded-md border border-input bg-card px-2 text-sm text-foreground";
export const textLinkClass = "text-sm text-link hover:text-[#23618e]";

export function DataTable({
  children,
  label,
}: {
  children: ReactNode;
  label?: string;
}) {
  return (
    <div className="overflow-x-auto rounded-md border bg-card">
      <table
        aria-label={label}
        className="w-full border-collapse text-left text-sm [&_tbody_td]:px-4 [&_tbody_td]:py-3 [&_tbody_tr]:border-b [&_tbody_tr]:border-border [&_tbody_tr:last-child]:border-b-0 [&_tbody_tr:hover]:bg-secondary [&_thead_th]:h-12 [&_thead_th]:border-b [&_thead_th]:border-border [&_thead_th]:px-4 [&_thead_th]:font-semibold [&_thead_th]:text-muted-foreground"
      >
        {children}
      </table>
    </div>
  );
}

export function StatusBadge({
  active,
  activeLabel = "Ativo",
  inactiveLabel = "Inativo",
}: {
  active: boolean;
  activeLabel?: string;
  inactiveLabel?: string;
}) {
  return (
    <span
      className={cn(
        "inline-flex rounded-full px-2 py-1 text-[11px] leading-none font-bold text-white",
        active ? "bg-primary" : "bg-[#8d9baa]",
      )}
    >
      {active ? activeLabel : inactiveLabel}
    </span>
  );
}

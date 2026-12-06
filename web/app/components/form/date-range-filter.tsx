"use client";

import * as React from "react";
import { format } from "date-fns";
import { ptBR } from "date-fns/locale";
import { CalendarIcon } from "lucide-react";
import { type DateRange } from "react-day-picker";

import { CustomDateRange } from "@/app/hooks/use-date-range-filter";
import { cn } from "@/lib/utils";

import { Button } from "../ui/button";
import { Calendar } from "../ui/calendar";
import { Popover, PopoverContent, PopoverTrigger } from "../ui/popover";

function toCalendarRange(value: CustomDateRange | null): DateRange | undefined {
  if (!value) return undefined;

  return {
    from: value.start,
    to: value.end,
  };
}

export interface DateRangeFilterProps {
  value: CustomDateRange | null;
  onChange: (range: CustomDateRange | null) => void;
  placeholder?: string;
  label?: string;
  className?: string;
}

export function DateRangeFilter({
  value,
  onChange,
  placeholder = "Selecione o período",
  label,
  className,
}: DateRangeFilterProps) {
  const [isPopoverOpen, setIsPopoverOpen] = React.useState(false);
  const [draftRange, setDraftRange] = React.useState<DateRange | undefined>(() =>
    toCalendarRange(value),
  );

  // The draft is only visible while the popover is open, so resetting it from
  // `value` on every open/close keeps it in step without an effect.
  const handlePopoverChange = (open: boolean) => {
    setDraftRange(toCalendarRange(value));
    setIsPopoverOpen(open);
  };

  const handleDayClick = React.useCallback(
    (day: Date) => {
      setDraftRange((currentRange) => {
        if (!currentRange?.from || currentRange.to) {
          return { from: day, to: undefined };
        }

        const isSameOrAfterStart = day.getTime() >= currentRange.from.getTime();
        const nextRange = isSameOrAfterStart
          ? { from: currentRange.from, to: day }
          : { from: day, to: currentRange.from };

        onChange({
          start: nextRange.from,
          end: nextRange.to,
        });

        return nextRange;
      });
    },
    [onChange],
  );

  const displayText = React.useMemo(() => {
    if (!value) return placeholder;

    const startFormatted = format(value.start, "P", { locale: ptBR });
    const endFormatted = format(value.end, "P", { locale: ptBR });

    return `${startFormatted} - ${endFormatted}`;
  }, [placeholder, value]);

  return (
    <div className={cn("flex flex-col gap-1", className)}>
      {label && <label className="text-sm font-normal text-muted-foreground">{label}</label>}
      <Popover open={isPopoverOpen} onOpenChange={handlePopoverChange}>
        <PopoverTrigger asChild>
          <Button
            variant="outline"
            className={cn(
              "min-w-52 justify-start text-left font-normal",
              !value && "text-muted-foreground",
            )}
          >
            <CalendarIcon className="mr-1 h-4 w-4" />
            <span>{displayText}</span>
          </Button>
        </PopoverTrigger>
        <PopoverContent className="w-lg p-0" align="start">
          <Calendar
            mode="range"
            selected={draftRange}
            captionLayout="dropdown-years"
            onDayClick={handleDayClick}
            numberOfMonths={2}
            locale={ptBR}
            className="w-full items-center rounded-md border shadow-sm"
          />
        </PopoverContent>
      </Popover>
    </div>
  );
}

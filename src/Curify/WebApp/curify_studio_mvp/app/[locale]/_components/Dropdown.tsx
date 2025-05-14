"use client";
import { useEffect, useRef, useState } from "react";

type Direction = "bottom-right" | "bottom-left" | "top-right" | "top-left";

interface Props {
  able: boolean;
  trigger: React.ReactNode;
  children: React.ReactNode;
}

export default function Dropdown({ able, trigger, children }: Props) {
  const [open, setOpen] = useState(false);
  const [direction, setDirection] = useState<Direction>("bottom-right");
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (open && ref.current) {
      const rect = ref.current.getBoundingClientRect();
      const atTop = rect.top < window.innerHeight / 2;
      const atLeft = rect.left < window.innerWidth / 2;
      setDirection(
        ((atTop ? "top" : "bottom") +
          "-" +
          (atLeft ? "left" : "right")) as Direction
      );
    }
  }, [open]);

  const positionClass = {
    "top-left": "top-full left-0 origin-top-left",
    "top-right": "top-full right-0 origin-top-right",
    "bottom-left": "bottom-full left-0 origin-bottom-left",
    "bottom-right": "bottom-full right-0 origin-bottom-right",
  }[direction];

  const offsetClass = {
    "top-left": "-translate-y-2",
    "top-right": "-translate-y-2",
    "bottom-left": "translate-y-2",
    "bottom-right": "translate-y-2",
  }[direction];

  return (
    <div
      ref={ref}
      className={`relative inline-block`}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
    >
      {trigger}
      <div
        className={`w-full absolute z-50 transition duration-200 transform ${
          open && able
            ? `opacity-100 scale-100 translate-y-0`
            : `opacity-0 scale-95 ${offsetClass} pointer-events-none`
        } ${positionClass}`}
      >
        <div className="rounded shadow bg-white p-2 border text-sm text-gray-700">
          {children}
        </div>
      </div>
    </div>
  );
}

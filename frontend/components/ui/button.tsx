import { ButtonHTMLAttributes, forwardRef } from "react";

import { cn } from "@/lib/utils";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost";
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { className, variant = "primary", ...props },
  ref
) {
  return (
    <button
      ref={ref}
      className={cn(
        "inline-flex items-center justify-center rounded-full px-4 py-2 text-sm font-medium transition",
        variant === "primary" && "bg-ink text-white hover:bg-slate-800",
        variant === "secondary" && "bg-accent text-white hover:bg-blue-700",
        variant === "ghost" && "bg-white text-ink ring-1 ring-line hover:bg-slate-50",
        className
      )}
      {...props}
    />
  );
});

"use client";

import { useLanguage } from "@/lib/i18n";
import { WorkflowStep } from "@/types/api";

import { Badge } from "./ui/badge";
import { Card } from "./ui/card";

const statusTone: Record<string, "default" | "positive" | "warning" | "danger"> = {
  pending: "default",
  running: "warning",
  completed: "positive",
  failed: "danger"
};

export function WorkflowTimeline({ steps }: { steps: WorkflowStep[] }) {
  const { m } = useLanguage();

  return (
    <Card>
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.workflow.title}</p>
          <h3 className="text-xl font-semibold">{m.workflow.subtitle}</h3>
        </div>
      </div>

      <div className="space-y-4">
        {steps.map((step, index) => (
          <div key={step.step} className="flex gap-4">
            <div className="flex w-8 flex-col items-center">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-900 text-xs font-semibold text-white">
                {index + 1}
              </div>
              {index < steps.length - 1 ? <div className="mt-2 h-full w-px bg-line" /> : null}
            </div>
            <div className="flex-1 rounded-2xl border border-line bg-slate-50 p-4">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <p className="font-medium capitalize">{m.labels[step.step as keyof typeof m.labels] ?? step.step.replace(/_/g, " ")}</p>
                  <p className="mt-1 text-sm text-slate-600">{step.detail ?? m.workflow.waiting}</p>
                </div>
                <Badge tone={statusTone[step.status] ?? "default"}>
                  {m.labels[step.status as keyof typeof m.labels] ?? step.status}
                </Badge>
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

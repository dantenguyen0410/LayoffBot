import React from "react";
import {
  EXPENSE_CATEGORIES,
  type ExpenseCategory,
  type ExpenseSummaryResponse,
} from "../types/expense";

interface MonthlySummaryProps {
  summary: ExpenseSummaryResponse | null;
  month: number;
  year: number;
  isLoading: boolean;
}

const MONTH_NAMES = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

const CATEGORY_COLORS: Record<ExpenseCategory, string> = {
  "Food & Dining": "bg-amber-500",
  Transport: "bg-sky-500",
  Shopping: "bg-purple-500",
  Other: "bg-slate-500",
};

function formatCurrency(value: string | number): string {
  const num = typeof value === "number" ? value : Number(value || 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number.isNaN(num) ? 0 : num);
}

export const MonthlySummary: React.FC<MonthlySummaryProps> = ({
  summary,
  month,
  year,
  isLoading,
}) => {
  const totalNum = summary ? Number(summary.total_amount) : 0;
  const periodLabel = `${MONTH_NAMES[month - 1] ?? "Month"} ${year}`;

  return (
    <section className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-sm font-semibold text-slate-900 uppercase tracking-wide">
            Monthly Summary
          </h2>
          <span className="text-xs font-medium text-slate-500 bg-slate-100 px-2.5 py-1 rounded-full">
            {periodLabel}
          </span>
        </div>

        <div className="mt-4 pb-4 border-b border-slate-100">
          <p className="text-xs text-slate-500">Total Spent</p>
          {isLoading ? (
            <div className="h-9 w-36 bg-slate-100 animate-pulse rounded mt-1" />
          ) : (
            <p className="text-3xl font-bold text-slate-900 tracking-tight mt-0.5">
              {formatCurrency(totalNum)}
            </p>
          )}
        </div>

        <div className="mt-4 space-y-3">
          <p className="text-xs font-medium text-slate-500 uppercase tracking-wide">
            By Category
          </p>
          {EXPENSE_CATEGORIES.map((category) => {
            const catValue = summary
              ? Number(summary.by_category[category] ?? 0)
              : 0;
            const pct =
              totalNum > 0 ? Math.min(100, (catValue / totalNum) * 100) : 0;

            return (
              <div key={category} className="space-y-1">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-700 font-medium">{category}</span>
                  <span className="text-slate-900 font-semibold tabular-nums">
                    {formatCurrency(catValue)}
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${CATEGORY_COLORS[category]}`}
                    style={{ width: `${pct.toFixed(1)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};

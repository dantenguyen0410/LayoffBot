import React from "react";
import { ExpenseCategory, ExpenseSummaryResponse } from "../types/expense";

interface MonthlySummaryProps {
  summary: ExpenseSummaryResponse | null;
  monthLabel: string;
  selectedCategory: ExpenseCategory | "";
  onSelectCategory: (category: ExpenseCategory | "") => void;
}

export const MonthlySummary: React.FC<MonthlySummaryProps> = ({
  summary,
  monthLabel,
  selectedCategory,
  onSelectCategory,
}) => {
  const totalCount = summary
    ? summary.category_totals.reduce((acc, item) => acc + item.count, 0)
    : 0;

  return (
    <section className="space-y-4" aria-label="Monthly Spending Summary">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-indigo-600 text-white rounded-xl p-5 shadow-sm flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-indigo-100 font-semibold">
              Monthly Total Spend
            </span>
            <span className="text-xs bg-indigo-500/70 px-2 py-0.5 rounded-full">
              {monthLabel}
            </span>
          </div>
          <div className="text-3xl font-bold mt-2">
            ${summary ? summary.monthly_total : "0.00"}
          </div>
          <p className="text-xs text-indigo-100 mt-1">
            {totalCount} {totalCount === 1 ? "expense" : "expenses"} recorded
          </p>
        </div>

        <div className="md:col-span-2 bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-slate-800">
              Category Breakdown
            </h2>
            <span className="text-xs text-slate-500">
              Click a category to filter list
            </span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            {(summary?.category_totals ?? []).map((row) => {
              const active = selectedCategory === row.category;
              return (
                <button
                  key={row.category}
                  type="button"
                  onClick={() =>
                    onSelectCategory(active ? "" : row.category)
                  }
                  className={`text-left rounded-lg border p-3 transition ${
                    active
                      ? "border-indigo-600 bg-indigo-50 ring-1 ring-indigo-600"
                      : "border-slate-200 hover:border-indigo-300 bg-slate-50/60"
                  }`}
                >
                  <div className="text-xs font-medium text-slate-600 truncate">
                    {row.category}
                  </div>
                  <div className="text-base font-bold text-slate-900 mt-1">
                    ${row.total}
                  </div>
                  <div className="text-[11px] text-slate-500">
                    {row.count} {row.count === 1 ? "item" : "items"}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
};

import React from "react";
import type { Expense, ExpenseCategory } from "../types/expense";

interface ExpenseListProps {
  expenses: Expense[];
  isLoading: boolean;
  hasActiveCategoryFilter: boolean;
  onRequestDelete: (expense: Expense) => void;
}

const CATEGORY_BADGES: Record<ExpenseCategory, string> = {
  "Food & Dining": "bg-amber-50 text-amber-800 border-amber-200",
  Transport: "bg-sky-50 text-sky-800 border-sky-200",
  Shopping: "bg-purple-50 text-purple-800 border-purple-200",
  Other: "bg-slate-100 text-slate-700 border-slate-200",
};

function formatCurrency(value: string): string {
  const num = Number(value || 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number.isNaN(num) ? 0 : num);
}

export const ExpenseList: React.FC<ExpenseListProps> = ({
  expenses,
  isLoading,
  hasActiveCategoryFilter,
  onRequestDelete,
}) => {
  if (isLoading) {
    return (
      <section className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-3">
        <div className="h-12 bg-slate-100 animate-pulse rounded-lg" />
        <div className="h-12 bg-slate-100 animate-pulse rounded-lg" />
        <div className="h-12 bg-slate-100 animate-pulse rounded-lg" />
      </section>
    );
  }

  if (expenses.length === 0) {
    return (
      <section className="bg-white border border-slate-200 rounded-xl p-8 text-center shadow-sm">
        <div className="w-12 h-12 rounded-full bg-indigo-50 text-indigo-600 mx-auto flex items-center justify-center text-lg font-semibold mb-3">
          $0
        </div>
        <h3 className="text-base font-semibold text-slate-900">
          {hasActiveCategoryFilter
            ? "No expenses match this filter"
            : "No expenses recorded for this month"}
        </h3>
        <p className="text-sm text-slate-500 mt-1 max-w-sm mx-auto">
          {hasActiveCategoryFilter
            ? "Try switching the category or month filter above, or add a new expense using the Quick-Add form."
            : "Use the Quick-Add form above to log your first expense in seconds."}
        </p>
      </section>
    );
  }

  return (
    <section className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
      <div className="px-5 py-3.5 border-b border-slate-100 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-slate-900 uppercase tracking-wide">
          Recent Expenses
        </h2>
        <span className="text-xs text-slate-500">Newest first</span>
      </div>
      <ul className="divide-y divide-slate-100">
        {expenses.map((expense) => (
          <li
            key={expense.id}
            className="px-5 py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-2 hover:bg-slate-50 transition"
          >
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${CATEGORY_BADGES[expense.category]}`}
                >
                  {expense.category}
                </span>
                <span className="text-xs text-slate-500 tabular-nums">
                  {expense.expense_date}
                </span>
              </div>
              {expense.note && (
                <p className="text-sm text-slate-700 mt-1 truncate">
                  {expense.note}
                </p>
              )}
            </div>

            <div className="flex items-center justify-between sm:justify-end gap-4">
              <span className="text-base font-semibold text-slate-900 tabular-nums">
                {formatCurrency(expense.amount)}
              </span>
              <button
                type="button"
                onClick={() => onRequestDelete(expense)}
                aria-label={`Delete ${expense.category} expense of ${formatCurrency(expense.amount)}`}
                className="text-xs font-medium text-rose-600 hover:text-rose-800 hover:bg-rose-50 px-2.5 py-1.5 rounded-lg transition"
              >
                Delete
              </button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
};

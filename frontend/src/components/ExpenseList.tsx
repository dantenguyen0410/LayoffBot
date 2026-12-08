import React from "react";
import { Trash2, Receipt } from "lucide-react";
import { Expense } from "../types/expense";

interface ExpenseListProps {
  expenses: Expense[];
  loading: boolean;
  onRequestDelete: (expense: Expense) => void;
}

export const ExpenseList: React.FC<ExpenseListProps> = ({
  expenses,
  loading,
  onRequestDelete,
}) => {
  if (loading) {
    return (
      <div className="py-10 text-center text-sm text-slate-500">
        Loading expenses...
      </div>
    );
  }

  if (expenses.length === 0) {
    return (
      <div className="py-12 px-4 text-center">
        <div className="mx-auto w-12 h-12 rounded-full bg-indigo-50 text-indigo-600 flex items-center justify-center mb-3">
          <Receipt className="w-6 h-6" />
        </div>
        <h3 className="text-sm font-semibold text-slate-800">
          No expenses found
        </h3>
        <p className="text-xs text-slate-500 mt-1">
          Add your first expense using the Quick-Add form or adjust your month
          and category filters.
        </p>
      </div>
    );
  }

  return (
    <ul className="divide-y divide-slate-100">
      {expenses.map((item) => (
        <li
          key={item.id}
          className="py-3 flex items-center justify-between gap-3 hover:bg-slate-50/70 px-2 rounded-lg transition"
        >
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="inline-block px-2 py-0.5 text-[11px] font-medium rounded-full bg-indigo-50 text-indigo-700">
                {item.category}
              </span>
              <span className="text-xs text-slate-500">
                {item.expense_date}
              </span>
            </div>
            {item.note && (
              <p className="text-sm text-slate-700 mt-1 truncate">{item.note}</p>
            )}
          </div>
          <div className="flex items-center gap-3 shrink-0">
            <span className="text-sm font-bold text-slate-900">
              ${item.amount}
            </span>
            <button
              type="button"
              aria-label={`Delete expense $${item.amount}`}
              onClick={() => onRequestDelete(item)}
              className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
};

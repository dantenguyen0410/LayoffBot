import React from "react";
import type { Expense } from "../types/expense";

interface DeleteSafeguardProps {
  expense: Expense | null;
  isDeleting: boolean;
  onCancel: () => void;
  onConfirm: (expense: Expense) => Promise<void>;
}

export const DeleteSafeguard: React.FC<DeleteSafeguardProps> = ({
  expense,
  isDeleting,
  onCancel,
  onConfirm,
}) => {
  if (!expense) return null;

  const formattedAmount = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(Number(expense.amount || 0));

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="delete-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4"
    >
      <div className="bg-white rounded-xl border border-slate-200 shadow-xl max-w-md w-full p-5 space-y-4">
        <div>
          <h3
            id="delete-dialog-title"
            className="text-base font-semibold text-slate-900"
          >
            Delete this expense?
          </h3>
          <p className="text-sm text-slate-600 mt-1">
            This action permanently removes the expense and updates your monthly
            summary.
          </p>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-sm space-y-1">
          <div className="flex items-center justify-between">
            <span className="font-medium text-slate-800">
              {expense.category}
            </span>
            <span className="font-semibold text-slate-900 tabular-nums">
              {formattedAmount}
            </span>
          </div>
          <p className="text-xs text-slate-500">{expense.expense_date}</p>
          {expense.note && (
            <p className="text-xs text-slate-600 truncate">{expense.note}</p>
          )}
        </div>

        <div className="flex items-center justify-end gap-2 pt-1">
          <button
            type="button"
            onClick={onCancel}
            disabled={isDeleting}
            className="px-3.5 py-2 rounded-lg text-sm font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 disabled:opacity-50 transition"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={() => void onConfirm(expense)}
            disabled={isDeleting}
            className="px-3.5 py-2 rounded-lg text-sm font-medium text-white bg-rose-600 hover:bg-rose-700 disabled:bg-rose-400 transition"
          >
            {isDeleting ? "Deleting..." : "Confirm Delete"}
          </button>
        </div>
      </div>
    </div>
  );
};

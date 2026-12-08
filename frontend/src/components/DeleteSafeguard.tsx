import React from "react";
import { RotateCcw, X } from "lucide-react";
import { DeletedExpensePayload, Expense } from "../types/expense";

interface DeleteModalProps {
  expense: Expense | null;
  onCancel: () => void;
  onConfirm: (expense: Expense) => Promise<void>;
}

export const DeleteConfirmModal: React.FC<DeleteModalProps> = ({
  expense,
  onCancel,
  onConfirm,
}) => {
  if (!expense) return null;

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-900/40 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
    >
      <div className="bg-white rounded-xl max-w-sm w-full p-5 shadow-xl border border-slate-200">
        <h3 className="text-base font-bold text-slate-900">Delete expense?</h3>
        <p className="text-sm text-slate-600 mt-1.5">
          Remove <span className="font-semibold">${expense.amount}</span> in{" "}
          <span className="font-semibold">{expense.category}</span> ({" "}
          {expense.expense_date})?
        </p>
        <div className="mt-5 flex justify-end gap-2">
          <button
            type="button"
            onClick={onCancel}
            className="px-3.5 py-2 text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-lg transition"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={() => void onConfirm(expense)}
            className="px-3.5 py-2 text-xs font-semibold text-white bg-rose-600 hover:bg-rose-700 rounded-lg transition"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  );
};

interface UndoToastProps {
  deleted: DeletedExpensePayload | null;
  onUndo: (deleted: DeletedExpensePayload) => Promise<void>;
  onDismiss: () => void;
}

export const UndoToast: React.FC<UndoToastProps> = ({
  deleted,
  onUndo,
  onDismiss,
}) => {
  if (!deleted) return null;

  return (
    <div
      className="fixed bottom-4 right-4 z-50 bg-slate-900 text-white px-4 py-3 rounded-xl shadow-lg flex items-center gap-3 text-sm"
      role="status"
    >
      <span>
        Deleted <strong>${deleted.amount}</strong> ({deleted.category})
      </span>
      <button
        type="button"
        onClick={() => void onUndo(deleted)}
        className="inline-flex items-center gap-1 text-indigo-300 hover:text-indigo-200 font-semibold"
      >
        <RotateCcw className="w-3.5 h-3.5" />
        Undo
      </button>
      <button
        type="button"
        aria-label="Dismiss"
        onClick={onDismiss}
        className="text-slate-400 hover:text-white"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  );
};

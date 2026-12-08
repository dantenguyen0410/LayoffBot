import React, { useState } from "react";
import {
  EXPENSE_CATEGORIES,
  type ExpenseCategory,
  type ExpenseCreatePayload,
} from "../types/expense";

interface QuickAddFormProps {
  onSubmit: (payload: ExpenseCreatePayload) => Promise<void>;
  isSubmitting: boolean;
}

function getTodayIsoDate(): string {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export const QuickAddForm: React.FC<QuickAddFormProps> = ({
  onSubmit,
  isSubmitting,
}) => {
  const [amount, setAmount] = useState<string>("");
  const [category, setCategory] = useState<ExpenseCategory>("Food & Dining");
  const [expenseDate, setExpenseDate] = useState<string>(getTodayIsoDate());
  const [note, setNote] = useState<string>("");
  const [validationError, setValidationError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setValidationError(null);

    const parsedAmount = Number(amount);
    if (!amount.trim() || Number.isNaN(parsedAmount) || parsedAmount <= 0) {
      setValidationError("Amount must be strictly greater than $0.00.");
      return;
    }

    if (!expenseDate) {
      setValidationError("Please select a valid date.");
      return;
    }

    try {
      await onSubmit({
        amount: Math.round(parsedAmount * 100) / 100,
        category,
        expense_date: expenseDate,
        note: note.trim(),
      });
      setAmount("");
      setNote("");
      setExpenseDate(getTodayIsoDate());
    } catch (err) {
      setValidationError(
        err instanceof Error ? err.message : "Failed to save expense."
      );
    }
  };

  return (
    <section className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold text-slate-900 uppercase tracking-wide">
          Quick-Add Expense
        </h2>
        <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 font-medium">
          2–3 Taps
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3.5" noValidate>
        <div>
          <label
            htmlFor="expense-amount"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Amount (USD) *
          </label>
          <input
            id="expense-amount"
            type="number"
            inputMode="decimal"
            step="0.01"
            min="0.01"
            placeholder="0.00"
            value={amount}
            onChange={(e) => {
              setAmount(e.target.value);
              if (validationError) setValidationError(null);
            }}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            required
          />
        </div>

        <div>
          <label
            htmlFor="expense-category"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Category *
          </label>
          <select
            id="expense-category"
            value={category}
            onChange={(e) => setCategory(e.target.value as ExpenseCategory)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            {EXPENSE_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            htmlFor="expense-date"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Date *
          </label>
          <input
            id="expense-date"
            type="date"
            value={expenseDate}
            onChange={(e) => setExpenseDate(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            required
          />
        </div>

        <div>
          <label
            htmlFor="expense-note"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Note (Optional)
          </label>
          <input
            id="expense-note"
            type="text"
            maxLength={255}
            placeholder="e.g., Coffee with team"
            value={note}
            onChange={(e) => setNote(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        {validationError && (
          <p
            role="alert"
            className="text-xs text-rose-600 bg-rose-50 border border-rose-200 rounded-lg px-3 py-2"
          >
            {validationError}
          </p>
        )}

        <button
          type="submit"
          disabled={isSubmitting}
          className="w-full rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white font-medium text-sm py-2.5 px-4 transition shadow-sm"
        >
          {isSubmitting ? "Saving..." : "Add Expense"}
        </button>
      </form>
    </section>
  );
};

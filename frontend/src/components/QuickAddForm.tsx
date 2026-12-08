import React, { useState } from "react";
import { PlusCircle } from "lucide-react";
import {
  EXPENSE_CATEGORIES,
  ExpenseCategory,
  ExpenseCreatePayload,
} from "../types/expense";

interface QuickAddFormProps {
  onAdd: (payload: ExpenseCreatePayload) => Promise<void>;
}

function getTodayISO(): string {
  const now = new Date();
  const offset = now.getTimezoneOffset();
  const local = new Date(now.getTime() - offset * 60_000);
  return local.toISOString().slice(0, 10);
}

export const QuickAddForm: React.FC<QuickAddFormProps> = ({ onAdd }) => {
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState<ExpenseCategory>("Food & Dining");
  const [expenseDate, setExpenseDate] = useState(getTodayISO);
  const [note, setNote] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = Number(amount);
    if (!amount.trim() || Number.isNaN(parsed) || parsed <= 0) {
      setError("Please enter a positive amount greater than $0.00.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      await onAdd({
        amount: parsed,
        category,
        expense_date: expenseDate || getTodayISO(),
        note: note.trim(),
      });
      setAmount("");
      setNote("");
      setExpenseDate(getTodayISO());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save expense.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
      <h2 className="text-sm font-bold text-slate-800 mb-3">Quick-Add Expense</h2>
      <form onSubmit={handleSubmit} noValidate className="space-y-3.5">
        <div>
          <label
            htmlFor="amountInput"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Amount ($) <span className="text-rose-500">*</span>
          </label>
          <input
            id="amountInput"
            type="number"
            step="0.01"
            min="0.01"
            placeholder="e.g. 12.50"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          {error && (
            <p className="text-xs text-rose-600 mt-1 font-medium" role="alert">
              {error}
            </p>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label
              htmlFor="categoryInput"
              className="block text-xs font-medium text-slate-700 mb-1"
            >
              Category
            </label>
            <select
              id="categoryInput"
              value={category}
              onChange={(e) => setCategory(e.target.value as ExpenseCategory)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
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
              htmlFor="dateInput"
              className="block text-xs font-medium text-slate-700 mb-1"
            >
              Date
            </label>
            <input
              id="dateInput"
              type="date"
              value={expenseDate}
              onChange={(e) => setExpenseDate(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
        </div>

        <div>
          <label
            htmlFor="noteInput"
            className="block text-xs font-medium text-slate-700 mb-1"
          >
            Note (optional)
          </label>
          <input
            id="noteInput"
            type="text"
            maxLength={255}
            placeholder="e.g. Morning coffee"
            value={note}
            onChange={(e) => setNote(e.target.value)}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full inline-flex items-center justify-center gap-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold text-sm py-2.5 px-4 rounded-lg transition shadow-sm"
        >
          <PlusCircle className="w-4 h-4" />
          {submitting ? "Saving..." : "Add Expense"}
        </button>
      </form>
    </div>
  );
};

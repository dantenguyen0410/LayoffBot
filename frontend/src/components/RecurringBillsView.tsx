import React, { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { RecurringBillItem } from "../types/recurringBill";

interface Props {
  onUnpaidCountChange?: (count: number) => void;
}

export const RecurringBillsView: React.FC<Props> = ({ onUnpaidCountChange }) => {
  const defaultMonth = new Date().toISOString().slice(0, 7);
  const [month, setMonth] = useState(defaultMonth);
  const [items, setItems] = useState<RecurringBillItem[]>([]);
  const [unpaidCount, setUnpaidCount] = useState(0);
  const [name, setName] = useState("");
  const [expectedAmount, setExpectedAmount] = useState("");
  const [dueDay, setDueDay] = useState("1");
  const [error, setError] = useState<string | null>(null);

  const loadBills = async (targetMonth: string) => {
    try {
      const data = await apiClient.listRecurringBills(targetMonth);
      setItems(data.items);
      setUnpaidCount(data.unpaid_count);
      onUnpaidCountChange?.(data.unpaid_count);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load recurring bills");
    }
  };

  useEffect(() => {
    void loadBills(month);
  }, [month]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const amt = Number(expectedAmount);
    const day = Number(dueDay);
    if (!name.trim() || Number.isNaN(amt) || amt <= 0) {
      setError("Please enter a bill name and an expected amount greater than 0.");
      return;
    }
    if (!Number.isInteger(day) || day < 1 || day > 31) {
      setError("Due day must be an integer between 1 and 31.");
      return;
    }
    try {
      await apiClient.createRecurringBill({
        name: name.trim(),
        expected_amount: amt,
        due_day: day,
      });
      setName("");
      setExpectedAmount("");
      setDueDay("1");
      await loadBills(month);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create bill");
    }
  };

  const handleToggle = async (bill: RecurringBillItem) => {
    try {
      await apiClient.toggleBillPayment(bill.id, month, !bill.is_paid);
      await loadBills(month);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update bill payment");
    }
  };

  const handleDelete = async (billId: string) => {
    try {
      await apiClient.deleteRecurringBill(billId);
      await loadBills(month);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete bill");
    }
  };

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Monthly Recurring Bills Checklist</h2>
          <p className="text-sm text-slate-500">Track fixed monthly bills independently per month.</p>
        </div>
        <div className="flex items-center gap-3">
          <input
            type="month"
            value={month}
            onChange={(e) => setMonth(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
          />
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">
            {unpaidCount} Unpaid
          </span>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleCreate} className="bg-white p-4 rounded-xl border border-slate-200 grid grid-cols-1 sm:grid-cols-4 gap-3">
        <input
          type="text"
          placeholder="Bill name (e.g. Internet)"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          required
        />
        <input
          type="number"
          step="0.01"
          min="0.01"
          placeholder="Expected amount"
          value={expectedAmount}
          onChange={(e) => setExpectedAmount(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          required
        />
        <input
          type="number"
          min="1"
          max="31"
          placeholder="Due day (1-31)"
          value={dueDay}
          onChange={(e) => setDueDay(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          required
        />
        <button
          type="submit"
          className="rounded-lg bg-indigo-600 text-white px-4 py-2 text-sm font-medium hover:bg-indigo-700"
        >
          Add Bill
        </button>
      </form>

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {items.length === 0 ? (
          <p className="p-6 text-sm text-slate-500 text-center">No recurring bills yet.</p>
        ) : (
          items.map((bill) => (
            <div key={bill.id} className="p-4 flex items-center justify-between gap-4">
              <label className="flex items-center gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={bill.is_paid}
                  onChange={() => void handleToggle(bill)}
                  className="h-4 w-4 rounded border-slate-300 text-indigo-600"
                />
                <div>
                  <p className={`text-sm font-medium ${bill.is_paid ? "line-through text-slate-400" : "text-slate-900"}`}>
                    {bill.name}
                  </p>
                  <p className="text-xs text-slate-500">
                    Due day {bill.due_day} &bull; ${bill.expected_amount}
                  </p>
                </div>
              </label>
              <button
                type="button"
                onClick={() => void handleDelete(bill.id)}
                className="text-xs text-rose-600 hover:underline"
              >
                Remove
              </button>
            </div>
          ))
        )}
      </div>
    </section>
  );
};

import React, { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { SavingsGoal } from "../types/savingsGoal";

export const SavingsGoalsView: React.FC = () => {
  const [goals, setGoals] = useState<SavingsGoal[]>([]);
  const [name, setName] = useState("");
  const [targetAmount, setTargetAmount] = useState("");
  const [targetDate, setTargetDate] = useState("");
  const [txAmounts, setTxAmounts] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);

  const loadGoals = async () => {
    try {
      const data = await apiClient.listSavingsGoals();
      setGoals(data.items);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load savings goals");
    }
  };

  useEffect(() => {
    void loadGoals();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const amt = Number(targetAmount);
    if (!name.trim() || Number.isNaN(amt) || amt <= 0) {
      setError("Please enter a goal name and a target amount greater than 0.");
      return;
    }
    try {
      await apiClient.createSavingsGoal({
        name: name.trim(),
        target_amount: amt,
        target_date: targetDate || null,
      });
      setName("");
      setTargetAmount("");
      setTargetDate("");
      await loadGoals();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create savings goal");
    }
  };

  const handleTransaction = async (goalId: string, kind: "deposit" | "withdraw") => {
    const amt = Number(txAmounts[goalId]);
    if (Number.isNaN(amt) || amt <= 0) {
      setError("Transaction amount must be greater than 0.");
      return;
    }
    try {
      if (kind === "deposit") {
        await apiClient.depositSavings(goalId, amt);
      } else {
        await apiClient.withdrawSavings(goalId, amt);
      }
      setTxAmounts((prev) => ({ ...prev, [goalId]: "" }));
      await loadGoals();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Transaction failed");
    }
  };

  return (
    <section className="space-y-5">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Personal Savings Jars</h2>
        <p className="text-sm text-slate-500">Save toward targets without affecting your daily expense records.</p>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleCreate} className="bg-white p-4 rounded-xl border border-slate-200 grid grid-cols-1 sm:grid-cols-4 gap-3">
        <input
          type="text"
          placeholder="Goal name (e.g. Emergency Fund)"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          required
        />
        <input
          type="number"
          step="0.01"
          min="0.01"
          placeholder="Target amount"
          value={targetAmount}
          onChange={(e) => setTargetAmount(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          required
        />
        <input
          type="date"
          value={targetDate}
          onChange={(e) => setTargetDate(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          className="rounded-lg bg-indigo-600 text-white px-4 py-2 text-sm font-medium hover:bg-indigo-700"
        >
          Create Jar
        </button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {goals.map((goal) => (
          <div key={goal.id} className="bg-white p-5 rounded-xl border border-slate-200 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-slate-900">{goal.name}</h3>
              <span className="text-xs font-semibold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-full">
                {goal.progress_percentage}%
              </span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-2.5">
              <div
                className="bg-indigo-600 h-2.5 rounded-full"
                style={{ width: `${Math.min(100, goal.progress_percentage)}%` }}
              />
            </div>
            <div className="flex justify-between text-xs text-slate-600">
              <span>Saved: ${goal.saved_amount}</span>
              <span>Remaining: ${goal.remaining_amount}</span>
              <span>Target: ${goal.target_amount}</span>
            </div>
            {goal.target_date && (
              <p className="text-xs text-slate-400">Target date: {goal.target_date}</p>
            )}
            <div className="flex gap-2 pt-1">
              <input
                type="number"
                step="0.01"
                min="0.01"
                placeholder="Amount"
                value={txAmounts[goal.id] ?? ""}
                onChange={(e) =>
                  setTxAmounts((prev) => ({ ...prev, [goal.id]: e.target.value }))
                }
                className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
              />
              <button
                type="button"
                onClick={() => void handleTransaction(goal.id, "deposit")}
                className="rounded-lg bg-emerald-600 text-white px-3 py-1.5 text-xs font-medium hover:bg-emerald-700"
              >
                Deposit
              </button>
              <button
                type="button"
                onClick={() => void handleTransaction(goal.id, "withdraw")}
                className="rounded-lg bg-slate-700 text-white px-3 py-1.5 text-xs font-medium hover:bg-slate-800"
              >
                Withdraw
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};

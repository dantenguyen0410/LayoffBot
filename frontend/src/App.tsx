import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  createExpense,
  deleteExpense,
  fetchExpenses,
  fetchMonthlySummary,
} from "./api/client";
import {
  DeleteConfirmModal,
  UndoToast,
} from "./components/DeleteSafeguard";
import { ExpenseList } from "./components/ExpenseList";
import { FilterBar } from "./components/FilterBar";
import { MonthlySummary } from "./components/MonthlySummary";
import { QuickAddForm } from "./components/QuickAddForm";
import {
  DeletedExpensePayload,
  Expense,
  ExpenseCategory,
  ExpenseCreatePayload,
  ExpenseSummaryResponse,
} from "./types/expense";

function getCurrentMonthValue(): string {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  return `${y}-${m}`;
}

export const App: React.FC = () => {
  const [monthValue, setMonthValue] = useState(getCurrentMonthValue);
  const [selectedCategory, setSelectedCategory] = useState<
    ExpenseCategory | ""
  >("");
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [summary, setSummary] = useState<ExpenseSummaryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [pendingDelete, setPendingDelete] = useState<Expense | null>(null);
  const [lastDeleted, setLastDeleted] = useState<DeletedExpensePayload | null>(
    null
  );

  const { year, month, monthLabel } = useMemo(() => {
    const [yStr, mStr] = monthValue.split("-");
    const y = Number(yStr);
    const m = Number(mStr);
    const label = new Date(y, m - 1, 1).toLocaleString("en-US", {
      month: "short",
      year: "numeric",
    });
    return { year: y, month: m, monthLabel: label };
  }, [monthValue]);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [listData, summaryData] = await Promise.all([
        fetchExpenses({ year, month, category: selectedCategory }),
        fetchMonthlySummary(year, month),
      ]);
      setExpenses(listData.items);
      setSummary(summaryData);
    } finally {
      setLoading(false);
    }
  }, [year, month, selectedCategory]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleAdd = async (payload: ExpenseCreatePayload) => {
    await createExpense(payload);
    await loadData();
  };

  const handleConfirmDelete = async (expense: Expense) => {
    const res = await deleteExpense(expense.id);
    setPendingDelete(null);
    setLastDeleted(res.expense);
    await loadData();
  };

  const handleUndo = async (deleted: DeletedExpensePayload) => {
    await createExpense({
      amount: Number(deleted.amount),
      category: deleted.category,
      expense_date: deleted.expense_date,
      note: deleted.note,
    });
    setLastDeleted(null);
    await loadData();
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-5xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-lg bg-indigo-600 text-white flex items-center justify-center font-bold text-lg shadow-sm">
              $
            </div>
            <div>
              <h1 className="text-base font-bold leading-tight text-slate-900">
                Expense Tracker Lite
              </h1>
              <p className="text-xs text-slate-500">
                Zero-auth personal spending log &bull;{" "}
                <span className="font-medium text-indigo-600">{monthLabel}</span>
              </p>
            </div>
          </div>
          <input
            type="month"
            aria-label="Select Month and Year"
            value={monthValue}
            onChange={(e) => setMonthValue(e.target.value)}
            className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-6 space-y-6">
        <MonthlySummary
          summary={summary}
          monthLabel={monthLabel}
          selectedCategory={selectedCategory}
          onSelectCategory={setSelectedCategory}
        />

        <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          <div className="lg:col-span-5">
            <QuickAddForm onAdd={handleAdd} />
          </div>
          <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
            <FilterBar
              selectedCategory={selectedCategory}
              onSelectCategory={setSelectedCategory}
              totalCount={expenses.length}
            />
            <ExpenseList
              expenses={expenses}
              loading={loading}
              onRequestDelete={setPendingDelete}
            />
          </div>
        </section>
      </main>

      <DeleteConfirmModal
        expense={pendingDelete}
        onCancel={() => setPendingDelete(null)}
        onConfirm={handleConfirmDelete}
      />
      <UndoToast
        deleted={lastDeleted}
        onUndo={handleUndo}
        onDismiss={() => setLastDeleted(null)}
      />
    </div>
  );
};

export default App;

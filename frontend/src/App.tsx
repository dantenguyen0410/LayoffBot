import React, { useState } from "react";
import { ExpensesView } from "./components/ExpensesView";
import { RecurringBillsView } from "./components/RecurringBillsView";
import { SavingsGoalsView } from "./components/SavingsGoalsView";

type Tab = "expenses" | "bills" | "savings";

export default function App() {
  const [tab, setTab] = useState<Tab>("expenses");
  const [unpaidCount, setUnpaidCount] = useState(0);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-5xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white font-bold flex items-center justify-center text-sm">
              ET
            </div>
            <div>
              <h1 className="text-base font-semibold text-slate-900">
                Expense Tracker Lite
              </h1>
              <p className="text-xs text-slate-500">Zero-Auth Mode</p>
            </div>
          </div>
          <nav
            className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg"
            aria-label="Primary Tabs"
          >
            <button
              type="button"
              onClick={() => setTab("expenses")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition ${
                tab === "expenses"
                  ? "bg-white shadow-sm text-indigo-600"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Expenses
            </button>
            <button
              type="button"
              onClick={() => setTab("bills")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium flex items-center gap-1.5 transition ${
                tab === "bills"
                  ? "bg-white shadow-sm text-indigo-600"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Recurring Bills
              <span className="px-1.5 py-0.5 text-xs rounded-full bg-amber-100 text-amber-800 font-semibold">
                {unpaidCount}
              </span>
            </button>
            <button
              type="button"
              onClick={() => setTab("savings")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition ${
                tab === "savings"
                  ? "bg-white shadow-sm text-indigo-600"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Savings Jars
            </button>
          </nav>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-6">
        {tab === "expenses" && <ExpensesView />}
        {tab === "bills" && (
          <RecurringBillsView onUnpaidCountChange={setUnpaidCount} />
        )}
        {tab === "savings" && <SavingsGoalsView />}
      </main>
    </div>
  );
}

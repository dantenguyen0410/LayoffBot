import React, { useCallback, useEffect, useState } from "react";
import {
  createExpense,
  deleteExpense,
  fetchExpenses,
  fetchExpenseSummary,
} from "../api/expensesApi";
import type {
  Expense,
  ExpenseCreatePayload,
  ExpenseFilters,
  ExpenseSummaryResponse,
} from "../types/expense";
import { DeleteSafeguard } from "./DeleteSafeguard";
import { ExpenseList } from "./ExpenseList";
import { FilterBar } from "./FilterBar";
import { MonthlySummary } from "./MonthlySummary";
import { QuickAddForm } from "./QuickAddForm";

export const ExpensesView: React.FC = () => {
  const now = new Date();
  const [filters, setFilters] = useState<ExpenseFilters>({
    category: "All",
    month: now.getMonth() + 1,
    year: now.getFullYear(),
  });
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [summary, setSummary] = useState<ExpenseSummaryResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [isDeleting, setIsDeleting] = useState<boolean>(false);
  const [pendingDelete, setPendingDelete] = useState<Expense | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadData = useCallback(async (activeFilters: ExpenseFilters) => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const [listRes, summaryRes] = await Promise.all([
        fetchExpenses({
          category: activeFilters.category,
          month: activeFilters.month,
          year: activeFilters.year,
        }),
        fetchExpenseSummary(activeFilters.month, activeFilters.year),
      ]);
      setExpenses(listRes.items);
      setTotalCount(listRes.total_count);
      setSummary(summaryRes);
    } catch (err) {
      setErrorMessage(
        err instanceof Error ? err.message : "Failed to load expenses."
      );
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadData(filters);
  }, [filters, loadData]);

  const handleCreate = async (payload: ExpenseCreatePayload) => {
    setIsSubmitting(true);
    try {
      await createExpense(payload);
      await loadData(filters);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleConfirmDelete = async (expense: Expense) => {
    setIsDeleting(true);
    setErrorMessage(null);
    try {
      await deleteExpense(expense.id);
      setPendingDelete(null);
      await loadData(filters);
    } catch (err) {
      setErrorMessage(
        err instanceof Error ? err.message : "Failed to delete expense."
      );
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="space-y-6">
      {errorMessage && (
        <div
          role="alert"
          className="bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-xl px-4 py-3 flex items-center justify-between gap-2"
        >
          <span>{errorMessage}</span>
          <button
            type="button"
            onClick={() => void loadData(filters)}
            className="text-xs font-semibold underline hover:text-rose-900"
          >
            Retry
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <QuickAddForm onSubmit={handleCreate} isSubmitting={isSubmitting} />
        </div>
        <div className="lg:col-span-2">
          <MonthlySummary
            summary={summary}
            month={filters.month}
            year={filters.year}
            isLoading={isLoading}
          />
        </div>
      </div>

      <FilterBar
        filters={filters}
        onChange={setFilters}
        totalCount={totalCount}
      />

      <ExpenseList
        expenses={expenses}
        isLoading={isLoading}
        hasActiveCategoryFilter={filters.category !== "All"}
        onRequestDelete={setPendingDelete}
      />

      <DeleteSafeguard
        expense={pendingDelete}
        isDeleting={isDeleting}
        onCancel={() => setPendingDelete(null)}
        onConfirm={handleConfirmDelete}
      />
    </div>
  );
};

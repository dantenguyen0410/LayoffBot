import React from "react";
import {
  EXPENSE_CATEGORIES,
  type ExpenseCategory,
  type ExpenseFilters,
} from "../types/expense";

interface FilterBarProps {
  filters: ExpenseFilters;
  onChange: (next: ExpenseFilters) => void;
  totalCount: number;
}

const MONTHS = [
  { value: 1, label: "January" },
  { value: 2, label: "February" },
  { value: 3, label: "March" },
  { value: 4, label: "April" },
  { value: 5, label: "May" },
  { value: 6, label: "June" },
  { value: 7, label: "July" },
  { value: 8, label: "August" },
  { value: 9, label: "September" },
  { value: 10, label: "October" },
  { value: 11, label: "November" },
  { value: 12, label: "December" },
];

export const FilterBar: React.FC<FilterBarProps> = ({
  filters,
  onChange,
  totalCount,
}) => {
  const currentYear = new Date().getFullYear();
  const years = Array.from({ length: 7 }, (_, i) => currentYear - 4 + i);

  return (
    <section className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 flex-1">
          <div>
            <label
              htmlFor="filter-category"
              className="block text-xs font-medium text-slate-600 mb-1"
            >
              Category
            </label>
            <select
              id="filter-category"
              value={filters.category}
              onChange={(e) =>
                onChange({
                  ...filters,
                  category: e.target.value as ExpenseCategory | "All",
                })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="All">All Categories</option>
              {EXPENSE_CATEGORIES.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="filter-month"
              className="block text-xs font-medium text-slate-600 mb-1"
            >
              Month
            </label>
            <select
              id="filter-month"
              value={filters.month}
              onChange={(e) =>
                onChange({ ...filters, month: Number(e.target.value) })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              {MONTHS.map((m) => (
                <option key={m.value} value={m.value}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="filter-year"
              className="block text-xs font-medium text-slate-600 mb-1"
            >
              Year
            </label>
            <select
              id="filter-year"
              value={filters.year}
              onChange={(e) =>
                onChange({ ...filters, year: Number(e.target.value) })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              {years.map((y) => (
                <option key={y} value={y}>
                  {y}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex items-center justify-between sm:justify-end gap-3 pt-1 sm:pt-0">
          <span className="text-xs text-slate-500 whitespace-nowrap">
            {totalCount} {totalCount === 1 ? "entry" : "entries"}
          </span>
          {filters.category !== "All" && (
            <button
              type="button"
              onClick={() => onChange({ ...filters, category: "All" })}
              className="text-xs font-medium text-indigo-600 hover:text-indigo-800 whitespace-nowrap"
            >
              Clear category
            </button>
          )}
        </div>
      </div>
    </section>
  );
};

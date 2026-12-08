import React from "react";
import { EXPENSE_CATEGORIES, ExpenseCategory } from "../types/expense";

interface FilterBarProps {
  selectedCategory: ExpenseCategory | "";
  onSelectCategory: (category: ExpenseCategory | "") => void;
  totalCount: number;
}

export const FilterBar: React.FC<FilterBarProps> = ({
  selectedCategory,
  onSelectCategory,
  totalCount,
}) => {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-200">
      <div className="flex flex-wrap items-center gap-1.5">
        <button
          type="button"
          onClick={() => onSelectCategory("")}
          className={`px-3 py-1 rounded-full text-xs font-medium transition ${
            selectedCategory === ""
              ? "bg-indigo-600 text-white"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200"
          }`}
        >
          All
        </button>
        {EXPENSE_CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => onSelectCategory(cat)}
            className={`px-3 py-1 rounded-full text-xs font-medium transition ${
              selectedCategory === cat
                ? "bg-indigo-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>
      <span className="text-xs text-slate-500">
        Showing {totalCount} {totalCount === 1 ? "entry" : "entries"}
      </span>
    </div>
  );
};

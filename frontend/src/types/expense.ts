export type ExpenseCategory =
  | "Food & Dining"
  | "Transport"
  | "Shopping"
  | "Other";

export const EXPENSE_CATEGORIES: readonly ExpenseCategory[] = [
  "Food & Dining",
  "Transport",
  "Shopping",
  "Other",
] as const;

export interface Expense {
  id: string;
  amount: string;
  category: ExpenseCategory;
  expense_date: string;
  note: string;
  created_at: string;
}

export interface ExpenseCreatePayload {
  amount: number;
  category: ExpenseCategory;
  expense_date: string;
  note: string;
}

export interface ExpenseListResponse {
  items: Expense[];
  total_count: number;
}

export interface ExpenseDeleteResponse {
  deleted: boolean;
  id: string;
}

export interface ExpenseSummaryResponse {
  month: number;
  year: number;
  total_amount: string;
  by_category: Record<ExpenseCategory, string>;
}

export interface ExpenseFilters {
  category: ExpenseCategory | "All";
  month: number;
  year: number;
}

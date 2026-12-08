export type ExpenseCategory =
  | "Food & Dining"
  | "Transport"
  | "Shopping"
  | "Other";

export const EXPENSE_CATEGORIES: ExpenseCategory[] = [
  "Food & Dining",
  "Transport",
  "Shopping",
  "Other",
];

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
  expense_date?: string;
  note?: string;
}

export interface ExpenseListResponse {
  items: Expense[];
  total_count: number;
}

export interface CategoryTotal {
  category: ExpenseCategory;
  total: string;
  count: number;
}

export interface ExpenseSummaryResponse {
  year: number;
  month: number;
  monthly_total: string;
  category_totals: CategoryTotal[];
}

export interface DeletedExpensePayload {
  id: string;
  amount: string;
  category: ExpenseCategory;
  expense_date: string;
  note: string;
}

export interface ExpenseDeleteResponse {
  deleted: boolean;
  expense: DeletedExpensePayload;
}

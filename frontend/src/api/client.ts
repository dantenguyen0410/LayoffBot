import {
  Expense,
  ExpenseCategory,
  ExpenseCreatePayload,
  ExpenseDeleteResponse,
  ExpenseListResponse,
  ExpenseSummaryResponse,
} from "../types/expense";

const API_BASE = "/api/v1";

async function handleResponse<T>(resp: Response): Promise<T> {
  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(text || `Request failed with status ${resp.status}`);
  }
  return (await resp.json()) as T;
}

export async function fetchExpenses(params: {
  year?: number;
  month?: number;
  category?: ExpenseCategory | "";
}): Promise<ExpenseListResponse> {
  const query = new URLSearchParams();
  if (params.year) query.set("year", String(params.year));
  if (params.month) query.set("month", String(params.month));
  if (params.category) query.set("category", params.category);
  const qs = query.toString();
  const resp = await fetch(`${API_BASE}/expenses${qs ? `?${qs}` : ""}`);
  return handleResponse<ExpenseListResponse>(resp);
}

export async function createExpense(
  payload: ExpenseCreatePayload
): Promise<Expense> {
  const resp = await fetch(`${API_BASE}/expenses`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<Expense>(resp);
}

export async function deleteExpense(
  expenseId: string
): Promise<ExpenseDeleteResponse> {
  const resp = await fetch(`${API_BASE}/expenses/${expenseId}`, {
    method: "DELETE",
  });
  return handleResponse<ExpenseDeleteResponse>(resp);
}

export async function fetchMonthlySummary(
  year: number,
  month: number
): Promise<ExpenseSummaryResponse> {
  const query = new URLSearchParams({
    year: String(year),
    month: String(month),
  });
  const resp = await fetch(`${API_BASE}/expenses/summary?${query.toString()}`);
  return handleResponse<ExpenseSummaryResponse>(resp);
}

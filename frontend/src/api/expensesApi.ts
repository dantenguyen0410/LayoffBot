import type {
  Expense,
  ExpenseCategory,
  ExpenseCreatePayload,
  ExpenseDeleteResponse,
  ExpenseListResponse,
  ExpenseSummaryResponse,
} from "../types/expense";

const API_ORIGIN = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

async function parseJsonOrThrow<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const errorBody = (await response.json()) as {
        detail?: string | Array<{ msg?: string }>;
      };
      if (typeof errorBody.detail === "string") {
        message = errorBody.detail;
      } else if (Array.isArray(errorBody.detail) && errorBody.detail.length > 0) {
        message = errorBody.detail
          .map((item) => item.msg || "Validation error")
          .join(", ");
      }
    } catch {
      // Ignore JSON parse errors on non-JSON error responses
    }
    throw new Error(message);
  }
  return (await response.json()) as T;
}

export async function fetchExpenses(params: {
  category?: ExpenseCategory | "All";
  month?: number;
  year?: number;
}): Promise<ExpenseListResponse> {
  const query = new URLSearchParams();
  if (params.category && params.category !== "All") {
    query.set("category", params.category);
  }
  if (params.month !== undefined) {
    query.set("month", String(params.month));
  }
  if (params.year !== undefined) {
    query.set("year", String(params.year));
  }
  const qs = query.toString();
  const url = `${API_ORIGIN}/api/v1/expenses${qs ? `?${qs}` : ""}`;
  const response = await fetch(url, {
    headers: { Accept: "application/json" },
  });
  return parseJsonOrThrow<ExpenseListResponse>(response);
}

export async function createExpense(
  payload: ExpenseCreatePayload
): Promise<Expense> {
  const response = await fetch(`${API_ORIGIN}/api/v1/expenses`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  return parseJsonOrThrow<Expense>(response);
}

export async function deleteExpense(
  expenseId: string
): Promise<ExpenseDeleteResponse> {
  const response = await fetch(
    `${API_ORIGIN}/api/v1/expenses/${encodeURIComponent(expenseId)}`,
    {
      method: "DELETE",
      headers: { Accept: "application/json" },
    }
  );
  return parseJsonOrThrow<ExpenseDeleteResponse>(response);
}

export async function fetchExpenseSummary(
  month: number,
  year: number
): Promise<ExpenseSummaryResponse> {
  const query = new URLSearchParams({
    month: String(month),
    year: String(year),
  });
  const response = await fetch(
    `${API_ORIGIN}/api/v1/expenses/summary?${query.toString()}`,
    {
      headers: { Accept: "application/json" },
    }
  );
  return parseJsonOrThrow<ExpenseSummaryResponse>(response);
}

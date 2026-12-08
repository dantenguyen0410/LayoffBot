import { RecurringBillCreatePayload, RecurringBillListResponse } from "../types/recurringBill";
import { SavingsGoal, SavingsGoalCreatePayload, SavingsGoalListResponse } from "../types/savingsGoal";

const API_BASE = "/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") {
        detail = body.detail;
      } else if (Array.isArray(body.detail) && body.detail[0]?.msg) {
        detail = body.detail[0].msg;
      }
    } catch {
      // keep default message
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const apiClient = {
  listRecurringBills: (month: string) =>
    request<RecurringBillListResponse>(`/recurring-bills?month=${encodeURIComponent(month)}`),
  createRecurringBill: (payload: RecurringBillCreatePayload) =>
    request(`/recurring-bills`, { method: "POST", body: JSON.stringify(payload) }),
  toggleBillPayment: (billId: string, month: string, isPaid: boolean) =>
    request(`/recurring-bills/${billId}/payments/${month}`, {
      method: "PUT",
      body: JSON.stringify({ is_paid: isPaid }),
    }),
  deleteRecurringBill: (billId: string) =>
    request(`/recurring-bills/${billId}`, { method: "DELETE" }),
  listSavingsGoals: () => request<SavingsGoalListResponse>("/savings-goals"),
  createSavingsGoal: (payload: SavingsGoalCreatePayload) =>
    request<SavingsGoal>("/savings-goals", { method: "POST", body: JSON.stringify(payload) }),
  depositSavings: (goalId: string, amount: number) =>
    request<SavingsGoal>(`/savings-goals/${goalId}/deposit`, {
      method: "POST",
      body: JSON.stringify({ amount }),
    }),
  withdrawSavings: (goalId: string, amount: number) =>
    request<SavingsGoal>(`/savings-goals/${goalId}/withdraw`, {
      method: "POST",
      body: JSON.stringify({ amount }),
    }),
};

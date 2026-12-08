export interface RecurringBillItem {
  id: string;
  name: string;
  expected_amount: string;
  due_day: number;
  is_paid: boolean;
  paid_at: string | null;
}

export interface RecurringBillListResponse {
  month: string;
  unpaid_count: number;
  items: RecurringBillItem[];
}

export interface RecurringBillCreatePayload {
  name: string;
  expected_amount: number;
  due_day: number;
}

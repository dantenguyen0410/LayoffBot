export interface SavingsGoal {
  id: string;
  name: string;
  target_amount: string;
  saved_amount: string;
  remaining_amount: string;
  progress_percentage: number;
  target_date: string | null;
}

export interface SavingsGoalListResponse {
  items: SavingsGoal[];
}

export interface SavingsGoalCreatePayload {
  name: string;
  target_amount: number;
  target_date?: string | null;
}

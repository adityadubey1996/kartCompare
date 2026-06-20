// Mirrors backend/models.py (Pydantic schemas).

export type Platform = "blinkit" | "zepto" | "swiggy" | "bigbasket";

export type JobStatus =
  | "pending"
  | "parsing"
  | "searching"
  | "done"
  | "failed";

export interface PlatformResult {
  name: string;
  price: string; // e.g. "₹109"
  mrp: string;
  quantity: string;
  in_stock: boolean;
  eta: string;
  platform: string;
  status?: "ok" | "not_found" | "uncertain" | "out_of_stock" | "no_price";
  match_confidence?: number | null;
}

export interface PlatformCoverage {
  priced_items: number;
  total_items: number;
  complete: boolean;
}

export interface ItemRow {
  item_name: string;
  quantity_desc: string;
  qty: number;
  prices: Record<string, PlatformResult | null>;
  cheapest: Platform | null;
  savings: number;
}

export interface CartTotals {
  blinkit: number | null;
  zepto: number | null;
  swiggy: number | null;
  bigbasket: number | null;
}

export interface CompareResult {
  items: ItemRow[];
  totals: CartTotals;
  coverage?: Record<string, PlatformCoverage>;
  cheapest_platform: Platform | null;
  total_savings: number;
  savings_reliable?: boolean;
}

export interface JobStatusResponse {
  job_id: string;
  status: JobStatus;
  progress: number;
  message: string;
  result: CompareResult | null;
  error: string | null;
}

export interface ConsentStatus {
  consent_given: boolean;
  policy_version: string | null;
  terms_version: string | null;
  created_at: string | null;
  current_policy_version: string;
  current_terms_version: string;
  up_to_date: boolean;
}

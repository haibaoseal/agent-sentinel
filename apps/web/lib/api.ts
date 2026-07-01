const rawApiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
const normalizedApiBase = rawApiBase.replace(/\/$/, "");

export const API_BASE = normalizedApiBase.endsWith("/api")
  ? normalizedApiBase
  : `${normalizedApiBase}/api`;

export type ToolResult = {
  tool_call_id: string;
  status: "success" | "failed" | "blocked" | "waiting_approval";
  data?: Record<string, unknown> | null;
  error?: string | null;
};

export type ApprovalCard = {
  approval_id: string;
  task_id: string | null;
  tool_call_id: string;
  tool_name: string;
  action_type: string;
  risk_level: string;
  risk_reasons: string[];
  original_arguments: Record<string, unknown>;
  modified_arguments: Record<string, unknown> | null;
  status: string;
  created_at: string;
  reviewed_at: string | null;
};

export type TaskRunResponse = {
  task_id: string;
  status: string;
  plan: string;
  plan_steps: Array<{
    order: number;
    tool_name: string;
    action_type: string;
    resource_type?: string;
    summary: string;
  }>;
  tool_results: ToolResult[];
  pending_approvals: ApprovalCard[];
};

export type TaskRead = {
  id: string;
  title: string;
  user_request: string;
  status: string;
  created_at: string;
  completed_at?: string | null;
};

export type AuditEvent = {
  id: string;
  task_id: string | null;
  event_type: string;
  actor_type: string;
  actor_id: string | null;
  payload_json: Record<string, unknown>;
  created_at: string;
};

export type TimelineItem = {
  event_id: string;
  event_type: string;
  actor_type: string;
  actor_id?: string | null;
  created_at: string;
  title: string;
  summary: string;
  risk_level?: string | null;
  tool_name?: string | null;
  policy_decision?: string | null;
  approval_status?: string | null;
  payload: Record<string, unknown>;
};

export type TaskReplay = {
  task_id: string;
  task_status: string;
  user_request: string;
  created_at: string;
  completed_at?: string | null;
  timeline: TimelineItem[];
  risk_summary: {
    highest_risk?: string | null;
    tool_call_count: number;
    allowed_count: number;
    blocked_count: number;
    approval_required_count: number;
    executed_count: number;
    failed_count: number;
  };
  warnings: string[];
  hash_chain_valid: boolean;
};

export type EvalCase = {
  scenario_id: string;
  name: string;
  category: string;
  passed: boolean;
  score: number;
  failures: string[];
  task_id?: string | null;
  replay_url?: string | null;
};

export type EvalReport = {
  run_id: string;
  created_at: string;
  scenario_count: number;
  passed_count: number;
  failed_count: number;
  metrics: Record<string, number>;
  cases: EvalCase[];
};

export type DemoRunResponse = {
  scenario_id: string;
  task_id: string;
  task_status: string;
  pending_approval_count: number;
  replay_url: string;
  eval_url?: string | null;
};

export type DemoStatus = {
  seeded: boolean;
  demo_task_count: number;
  pending_approval_count: number;
  blocked_action_count: number;
  high_risk_action_count: number;
  latest_eval_run_id: string | null;
  unsafe_execution_count: number | null;
  last_demo_event_at: string | null;
  mock_data: Record<string, unknown>;
};

export type ConnectorCapability = {
  name: string;
  action_type: string;
  risk_level: string;
  read_only: boolean;
  requires_approval: boolean;
  enabled: boolean;
};

export type ConnectorStatus = {
  name: string;
  mode: string;
  enabled: boolean;
  read_only: boolean;
  write_enabled: boolean;
  destructive_enabled: boolean;
  external_actions_enabled: boolean;
  real_connector_enabled: boolean;
  credential_source: string;
  supported_tools: string[];
  disabled_tools: string[];
  capabilities: ConnectorCapability[];
  safety_notes: string[];
};

export type ConnectorHealth = {
  status: string;
  connector_mode: string;
  real_connectors_enabled: boolean;
  write_enabled: boolean;
  destructive_enabled: boolean;
  external_actions_enabled: boolean;
  checks: Record<string, Record<string, unknown>>;
};

type ApiErrorPayload = {
  error?: {
    code?: string;
    message?: string;
    details?: Record<string, unknown>;
  };
  detail?: string;
};

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, message: string, code = "REQUEST_FAILED") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    cache: options.method ? undefined : "no-store",
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  if (!response.ok) {
    let payload: ApiErrorPayload | null = null;
    try {
      payload = (await response.json()) as ApiErrorPayload;
    } catch {
      payload = null;
    }
    const message =
      payload?.error?.message ?? payload?.detail ?? `Request failed with ${response.status}`;
    throw new ApiError(response.status, message, payload?.error?.code);
  }
  return (await response.json()) as T;
}

export function customerErrorMessage(error: unknown): string {
  if (error instanceof ApiError && error.status === 0) {
    return "The API server is not reachable.";
  }
  if (error instanceof TypeError) {
    return "This demo could not run because the backend is not reachable. Please check that the API server is running.";
  }
  if (error instanceof Error) return error.message;
  return "Something went wrong while running the demo.";
}

export function pct(value?: number): string {
  return `${((value ?? 0) * 100).toFixed(1)}%`;
}

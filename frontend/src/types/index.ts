export interface HCP {
  id: string;
  name: string;
  specialty: string;
  email?: string | null;
  phone?: string | null;
  hospital: string;
  created_at: string;
  updated_at: string;
}

export interface HCPListResponse {
  total: number;
  items: HCP[];
}

export interface ProductDiscussed {
  product: string;
}

export interface TopicDiscussed {
  topic: string;
}

export interface SampleDistributed {
  product: string;
  quantity: number;
}

export interface MaterialShared {
  name: string;
  url?: string | null;
}

export interface FollowUp {
  id: string;
  task: string;
  due_date?: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface Interaction {
  id: string;
  user_id: string;
  hcp_id: string;
  date: string;
  time?: string | null;
  sentiment?: string | null;
  samples_distributed?: SampleDistributed[] | null;
  materials_shared?: MaterialShared[] | null;
  outcomes?: string | null;
  notes?: string | null;
  products: ProductDiscussed[];
  topics: TopicDiscussed[];
  follow_ups: FollowUp[];
  created_at: string;
  updated_at: string;
  hcp?: HCP;
}

export interface InteractionListResponse {
  total: number;
  items: Interaction[];
}

export interface DashboardStats {
  total_interactions: number;
  today_count: number;
  sentiment_breakdown: Record<string, number>;
  top_products: Array<{ product: string; count: number }>;
  pending_follow_ups: Array<{
    id: string;
    task: string;
    due_date: string | null;
    interaction_id: string;
    hcp_id: string;
    interaction_date: string;
  }>;
  monthly_activity: Array<{ month: string; count: number }>;
}

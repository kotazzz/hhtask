export interface Resource {
  id: number;
  name: string;
  description: string;
  created_at: string;
  updated_at: string;
  user_actions?: number;
}

export interface ResourceItem {
  id: number;
  name: string;
  value: string;
  resource_id: number;
  extra_info?: string;
}

export interface Role {
  id: number;
  name: string;
  description: string;
  created_at: string;
  updated_at: string;
}

export interface Permission {
  id: number;
  role_id: number;
  resource_id: number;
  actions: number;
  created_at: string;
  updated_at: string;
}

export interface UserAdmin {
  id: number;
  username: string;
  email: string;
  role_id: number | null;
  role_name: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ListResponse<T> {
  total: number;
  limit: number;
  offset: number;
  items: T[];
}

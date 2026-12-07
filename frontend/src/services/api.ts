import {
  LocationItem,
  PropertyCardItem,
  PropertyDetailItem,
  PropertyFilters,
  SourceItem,
  UserPreferences,
  UserProfile,
} from "@/types/property";

const API_BASE = "/api/v1";

let authToken: string | null = null;

export function setAuthToken(token: string | null) {
  authToken = token;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (authToken) {
    headers["Authorization"] = `Bearer ${authToken}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    throw new Error(`API error ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function authenticateTelegram(initData: string): Promise<{
  access_token: string;
  user: UserProfile;
}> {
  return request("/auth/telegram", {
    method: "POST",
    body: JSON.stringify({ init_data: initData }),
  });
}

export async function fetchLocations(popularOnly = false): Promise<LocationItem[]> {
  return request(`/locations?popular_only=${popularOnly}`);
}

export async function fetchDistricts(citySlug: string): Promise<LocationItem[]> {
  return request(`/locations/${encodeURIComponent(citySlug)}/districts`);
}

export async function fetchSources(): Promise<SourceItem[]> {
  return request("/sources");
}

export async function fetchProperties(filters: PropertyFilters): Promise<{
  items: PropertyCardItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}> {
  const params = new URLSearchParams();
  if (filters.deal_type) params.set("deal_type", filters.deal_type);
  if (filters.property_type) params.set("property_type", filters.property_type);
  if (filters.city_slug) params.set("city_slug", filters.city_slug);
  if (filters.district_slug) params.set("district_slug", filters.district_slug);
  if (filters.min_price) params.set("min_price", filters.min_price);
  if (filters.max_price) params.set("max_price", filters.max_price);
  params.set("currency", filters.currency);
  if (filters.min_area) params.set("min_area", filters.min_area);
  if (filters.max_area) params.set("max_area", filters.max_area);
  if (filters.rooms) params.set("rooms", filters.rooms);
  if (filters.new_only) params.set("new_only", "true");
  if (filters.source_codes?.length) params.set("source_codes", filters.source_codes.join(","));
  params.set("sort_by", filters.sort_by);
  params.set("page", String(filters.page));

  return request(`/properties?${params.toString()}`);
}

export async function fetchPropertyDetail(id: number): Promise<PropertyDetailItem> {
  return request(`/properties/${id}`);
}

export async function reportProperty(
  id: number,
  reason: string,
  telegramId?: number | null
): Promise<{ status: string; message: string }> {
  return request(`/properties/${id}/report`, {
    method: "POST",
    body: JSON.stringify({ reason, reporter_telegram_id: telegramId ?? undefined }),
  });
}

export async function updatePreferences(
  prefs: Partial<UserPreferences>
): Promise<UserPreferences> {
  return request("/users/me/preferences", {
    method: "PATCH",
    body: JSON.stringify(prefs),
  });
}

export async function deleteAccount(): Promise<{ message: string }> {
  return request("/users/me", { method: "DELETE" });
}

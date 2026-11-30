export interface Site {
  site_id: string;
  tenant_id: string;
  name: string;
  timezone: string;
  profile: string;
  lifecycle_state: string;
  configuration_version: string | null;
}

export interface Asset {
  asset_id: string;
  site_id: string;
  asset_type: string;
  name: string;
  manufacturer: string | null;
  model: string | null;
  lifecycle_state: string;
}

export interface Device {
  device_id: string;
  site_id: string;
  device_type: string;
  protocol: string;
  manufacturer: string | null;
  model: string | null;
  communication_state: string;
  firmware_version: string | null;
}

export interface Signal {
  signal_id: string;
  site_id: string;
  asset_id: string;
  semantic_name: string;
  quantity_kind: string;
  unit: string;
  value_type: string;
  direction: string;
  expected_period_ms: number | null;
}

export interface MeasurementEvent {
  event_id: string;
  site_id: string;
  asset_id: string;
  device_id: string | null;
  signal_id: string;
  timestamp_acquired: string;
  timestamp_received: string;
  value: number | string | boolean;
  unit: string;
  quality: string;
  provenance: string;
  source_protocol: string;
}

const baseUrl = (import.meta.env.VITE_PLATFORM_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

export async function health(path: "/health/live" | "/health/ready"): Promise<Record<string, string>> {
  const response = await fetch(`${baseUrl}${path}`, { method: "GET" });
  if (!response.ok) {
    throw new Error(`Health request failed: HTTP ${response.status}`);
  }
  return response.json() as Promise<Record<string, string>>;
}

async function request<T>(path: string, token: string): Promise<T> {
  const response = await fetch(`${baseUrl}${path}`, {
    method: "GET",
    headers: {
      Accept: "application/json",
      Authorization: `Bearer ${token}`
    }
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null;
    const detail = body?.detail || response.statusText || "Request failed";
    throw new Error(`HTTP ${response.status}: ${detail}`);
  }
  return response.json() as Promise<T>;
}

export const listSites = (token: string) =>
  request<Site[]>("/v1/sites?limit=500", token);

export const listAssets = (token: string, siteId: string) =>
  request<Asset[]>(`/v1/assets?site_id=${encodeURIComponent(siteId)}&limit=500`, token);

export const listDevices = (token: string, siteId: string) =>
  request<Device[]>(`/v1/devices?site_id=${encodeURIComponent(siteId)}&limit=500`, token);

export const listSignals = (token: string, siteId: string) =>
  request<Signal[]>(`/v1/signals?site_id=${encodeURIComponent(siteId)}&limit=500`, token);

export const listMeasurements = (token: string, siteId: string) =>
  request<MeasurementEvent[]>(
    `/v1/measurements?site_id=${encodeURIComponent(siteId)}&limit=200`,
    token
  );

import { getAccessToken, logout } from "./auth";

const API_BASE_URL = "/api";

export async function apiFetch(
  endpoint: string,
  options: RequestInit = {}
): Promise<Response> {
  const token = getAccessToken();

  if (!token) {
    throw new Error("Not authenticated");
  }

  const headers = new Headers(options.headers);

  headers.set("Authorization", `Bearer ${token}`);

  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    {
      ...options,
      headers,
    }
  );

  if (response.status === 401) {
    logout();
    window.dispatchEvent(new Event("auth:unauthorized"));
    throw new Error(
      "Session expired. Please login again."
    );
  }

  return response;
}

export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export type Repository = { id: number; name: string; status: string; created_at: string };
export type Inventory = { language: string; files: number; lines: number };
export type Evidence = { path: string; start_line: number; end_line: number; excerpt: string };
export type Finding = { id: number; category: string; severity: string; title: string; explanation: string; confidence: string; evidence: Evidence[] };

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json() as Promise<T>;
}

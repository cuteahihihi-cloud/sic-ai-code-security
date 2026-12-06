export interface Health {
  status: string;
  model_loaded?: boolean;
  stub?: boolean;
}

/** Gọi GET /health của AI Service. Ném lỗi nếu không kết nối được hoặc trả mã khác 2xx. */
export async function checkHealth(baseUrl: string, timeoutMs = 3000): Promise<Health> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${baseUrl.replace(/\/+$/, '')}/health`, { signal: ctrl.signal });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return (await res.json()) as Health;
  } finally {
    clearTimeout(timer);
  }
}

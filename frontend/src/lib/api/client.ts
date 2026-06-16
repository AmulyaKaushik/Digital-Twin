import { config } from "@/lib/config";

type RequestOptions = RequestInit & {
  authToken?: string;
};

export class ApiClient {
  constructor(private readonly baseUrl: string = config.apiBaseUrl) {}

  async request<TResponse>(path: string, options: RequestOptions = {}): Promise<TResponse> {
    const { authToken, headers, ...init } = options;
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
        ...headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API request failed with status ${response.status}`);
    }

    return response.json() as Promise<TResponse>;
  }
}

export const apiClient = new ApiClient();

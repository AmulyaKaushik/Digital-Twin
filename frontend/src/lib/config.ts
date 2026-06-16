export const config = {
  appName: process.env.NEXT_PUBLIC_APP_NAME ?? "Digital Twin",
  apiBaseUrl: process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1",
} as const;

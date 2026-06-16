import { apiClient } from "@/lib/api/client";
import type { TwinRecord } from "@/types/domain";

export const twinsApi = {
  list() {
    return apiClient.request<TwinRecord[]>("/twins");
  },
};

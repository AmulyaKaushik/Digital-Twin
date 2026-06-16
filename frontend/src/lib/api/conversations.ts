import { apiClient } from "@/lib/api/client";
import type { ConversationRecord } from "@/types/domain";

export const conversationsApi = {
  list() {
    return apiClient.request<ConversationRecord[]>("/conversations");
  },
};

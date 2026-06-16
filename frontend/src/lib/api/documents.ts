import { apiClient } from "@/lib/api/client";
import type { DocumentRecord } from "@/types/domain";

export const documentsApi = {
  list() {
    return apiClient.request<DocumentRecord[]>("/documents");
  },
};

export type TwinRecord = {
  id: string;
  displayName: string;
  ownerId: string;
  createdAt: string;
};

export type DocumentRecord = {
  id: string;
  filename: string;
  status: "pending" | "processing" | "ready" | "failed";
  createdAt: string;
};

export type ConversationRecord = {
  id: string;
  twinId: string;
  createdAt: string;
};

export type TwinRecord = {
  id: string;
  displayName: string;
  ownerId: string;
  createdAt: string;
};

export type DocumentRecord = {
  id: string;
  userId: string;
  filename: string;
  fileType: "txt" | "pdf" | "docx";
  uploadTimestamp: string;
  storagePath: string;
};

export type ConversationRecord = {
  id: string;
  twinId: string;
  createdAt: string;
};

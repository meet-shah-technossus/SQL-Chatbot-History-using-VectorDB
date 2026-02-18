export interface IntentValidationRequest {
  question: string;
  topK?: number;
  sessionId?: string;
}

export interface IntentValidationResponse {
  isValid: boolean;
  intentType: string;
  targetEntity?: string | null;
  filters?: Record<string, any> | null;
  reasonIfInvalid?: string | null;
  confidenceScore?: number | null;
  userQuestion: string;
  retrievedChunks: number;
  topSources: string[];
  sessionId: string;
  conversationContext?: string | null;
  requestTimestamp: string;  // ISO format timestamp when request was received
}

export interface ConversationHistoryItem {
  question: string;
  isValid: boolean;
  intentType: string;
  targetEntity?: string | null;
  filters?: Record<string, any> | null;
  timestamp: string;
}

export interface SessionHistoryResponse {
  sessionId: string;
  history: ConversationHistoryItem[];
  count: number;
}

export interface HealthCheckResponse {
  dotnetApi: string;
  pythonMicroservice: string;
  vectorStoreChunks: number;
  modelsLoaded: boolean;
}

export interface StatsResponse {
  collectionName: string;
  totalChunks: number;
  embeddingModel: string;
  intentLlmModel: string;
  topKDefault: number;
}

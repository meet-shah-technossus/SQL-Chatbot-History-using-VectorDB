using System.Text.Json.Serialization;

namespace IntentDetectionApi.Models;

public class IntentValidationRequest
{
    public string Question { get; set; } = string.Empty;
    
    public int? TopK { get; set; }
    
    public string? SessionId { get; set; }
}

// Internal model for deserializing from Python API (snake_case)
public class PythonIntentResponse
{
    [JsonPropertyName("is_valid")]
    public bool IsValid { get; set; }
    
    [JsonPropertyName("intent_type")]
    public string IntentType { get; set; } = string.Empty;
    
    [JsonPropertyName("target_entity")]
    public string? TargetEntity { get; set; }
    
    [JsonPropertyName("filters")]
    public Dictionary<string, object>? Filters { get; set; }
    
    [JsonPropertyName("reason_if_invalid")]
    public string? ReasonIfInvalid { get; set; }
    
    [JsonPropertyName("confidence_score")]
    public double? ConfidenceScore { get; set; }
    
    [JsonPropertyName("user_question")]
    public string UserQuestion { get; set; } = string.Empty;
    
    [JsonPropertyName("retrieved_chunks")]
    public int RetrievedChunks { get; set; }
    
    [JsonPropertyName("top_sources")]
    public List<string> TopSources { get; set; } = new();
    
    [JsonPropertyName("session_id")]
    public string SessionId { get; set; } = string.Empty;
    
    [JsonPropertyName("conversation_context")]
    public string? ConversationContext { get; set; }
    
    [JsonPropertyName("request_timestamp")]
    public string RequestTimestamp { get; set; } = string.Empty;
}

// Public model for API responses to frontend (will use camelCase via PropertyNamingPolicy)
public class IntentValidationResponse
{
    public bool IsValid { get; set; }
    public string IntentType { get; set; } = string.Empty;
    public string? TargetEntity { get; set; }
    public Dictionary<string, object>? Filters { get; set; }
    public string? ReasonIfInvalid { get; set; }
    public double? ConfidenceScore { get; set; }
    public string UserQuestion { get; set; } = string.Empty;
    public int RetrievedChunks { get; set; }
    public List<string> TopSources { get; set; } = new();
    public string SessionId { get; set; } = string.Empty;
    public string? ConversationContext { get; set; }
    public string RequestTimestamp { get; set; } = string.Empty;
}

public class BatchValidationRequest
{
    public List<string> Questions { get; set; } = new();
    public int? TopK { get; set; }
}

public class BatchValidationResponse
{
    public int Total { get; set; }
    public List<IntentValidationResponse> Results { get; set; } = new();
}

public class HealthCheckResponse
{
    [JsonPropertyName("status")]
    public string Status { get; set; } = string.Empty;
    
    [JsonPropertyName("vector_store_chunks")]
    public int VectorStoreChunks { get; set; }
    
    [JsonPropertyName("models_loaded")]
    public bool ModelsLoaded { get; set; }
}

public class StatsResponse
{
    [JsonPropertyName("collection_name")]
    public string CollectionName { get; set; } = string.Empty;
    
    [JsonPropertyName("total_chunks")]
    public int TotalChunks { get; set; }
    
    [JsonPropertyName("embedding_model")]
    public string EmbeddingModel { get; set; } = string.Empty;
    
    [JsonPropertyName("intent_llm_model")]
    public string IntentLlmModel { get; set; } = string.Empty;
    
    [JsonPropertyName("top_k_default")]
    public int TopKDefault { get; set; }
}

using System.Text;
using System.Text.Json;
using IntentDetectionApi.Models;

namespace IntentDetectionApi.Services;

public class PythonMicroserviceClient
{
    private readonly HttpClient _httpClient;
    private readonly ILogger<PythonMicroserviceClient> _logger;
    private readonly string _baseUrl;

    public PythonMicroserviceClient(
        HttpClient httpClient,
        IConfiguration configuration,
        ILogger<PythonMicroserviceClient> logger)
    {
        _httpClient = httpClient;
        _logger = logger;
        _baseUrl = configuration["PythonMicroservice:BaseUrl"] ?? "http://localhost:8000";
        _httpClient.BaseAddress = new Uri(_baseUrl);
        _httpClient.Timeout = TimeSpan.FromMinutes(5); // LLM inference can be slow
    }

    public async Task<HealthCheckResponse> HealthCheckAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync("/health");
            response.EnsureSuccessStatusCode();
            
            var content = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<HealthCheckResponse>(content, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });
            
            return result ?? throw new Exception("Failed to deserialize health check response");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice health check");
            throw;
        }
    }

    public async Task<IntentValidationResponse> ValidateIntentAsync(IntentValidationRequest request)
    {
        try
        {
            // Create a custom object for Python with snake_case naming
            var pythonRequest = new
            {
                question = request.Question,
                top_k = request.TopK,
                session_id = request.SessionId
            };
            
            var json = JsonSerializer.Serialize(pythonRequest, new JsonSerializerOptions
            {
                PropertyNamingPolicy = null, // Use exact property names
                DefaultIgnoreCondition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull
            });
            
            var content = new StringContent(json, Encoding.UTF8, "application/json");
            
            _logger.LogInformation("Calling Python microservice to validate: {Question} (Session: {SessionId})", request.Question, request.SessionId ?? "(null)");
            _logger.LogDebug("Sending to Python: {Json}", json);
            
            var response = await _httpClient.PostAsync("/api/validate", content);
            response.EnsureSuccessStatusCode();
            
            var responseContent = await response.Content.ReadAsStringAsync();
            
            // Deserialize from Python's snake_case response
            var pythonResult = JsonSerializer.Deserialize<PythonIntentResponse>(responseContent, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });
            
            if (pythonResult == null)
                throw new Exception("Failed to deserialize validation response");
            
            // Map to our public API model (which will serialize as camelCase to frontend)
            return new IntentValidationResponse
            {
                IsValid = pythonResult.IsValid,
                IntentType = pythonResult.IntentType,
                TargetEntity = pythonResult.TargetEntity,
                Filters = pythonResult.Filters,
                ReasonIfInvalid = pythonResult.ReasonIfInvalid,
                ConfidenceScore = pythonResult.ConfidenceScore,
                UserQuestion = pythonResult.UserQuestion,
                RetrievedChunks = pythonResult.RetrievedChunks,
                TopSources = pythonResult.TopSources,
                SessionId = pythonResult.SessionId,
                ConversationContext = pythonResult.ConversationContext,
                RequestTimestamp = pythonResult.RequestTimestamp
            };
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice validate endpoint");
            throw;
        }
    }

    public async Task<BatchValidationResponse> ValidateBatchAsync(BatchValidationRequest request)
    {
        try
        {
            var json = JsonSerializer.Serialize(request, new JsonSerializerOptions
            {
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            });
            
            var content = new StringContent(json, Encoding.UTF8, "application/json");
            
            _logger.LogInformation("Calling Python microservice to validate batch of {Count} questions", request.Questions.Count);
            
            var response = await _httpClient.PostAsync("/api/validate/batch", content);
            response.EnsureSuccessStatusCode();
            
            var responseContent = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<BatchValidationResponse>(responseContent, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });
            
            return result ?? throw new Exception("Failed to deserialize batch validation response");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice batch validate endpoint");
            throw;
        }
    }

    public async Task<StatsResponse> GetStatsAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync("/api/stats");
            response.EnsureSuccessStatusCode();
            
            var content = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<StatsResponse>(content, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });
            
            return result ?? throw new Exception("Failed to deserialize stats response");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice stats endpoint");
            throw;
        }
    }

    public async Task<object> GetSessionHistoryAsync(string sessionId)
    {
        try
        {
            var response = await _httpClient.GetAsync($"/api/session/{sessionId}/history");
            response.EnsureSuccessStatusCode();
            
            var content = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<object>(content, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });
            
            return result ?? throw new Exception("Failed to deserialize session history response");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice session history endpoint");
            throw;
        }
    }

    public async Task ClearSessionAsync(string sessionId)
    {
        try
        {
            var response = await _httpClient.DeleteAsync($"/api/session/{sessionId}");
            response.EnsureSuccessStatusCode();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calling Python microservice clear session endpoint");
            throw;
        }
    }
}

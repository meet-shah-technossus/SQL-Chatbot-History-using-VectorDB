using IntentDetectionApi.Models;
using IntentDetectionApi.Services;
using System.Text.Json;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container
builder.Services.AddOpenApi();

// Configure JSON serialization to use camelCase for API responses
builder.Services.ConfigureHttpJsonOptions(options =>
{
    options.SerializerOptions.PropertyNamingPolicy = JsonNamingPolicy.CamelCase;
    options.SerializerOptions.DefaultIgnoreCondition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull;
});

// Add CORS
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowReactApp",
        policy => policy
            .WithOrigins("http://localhost:3000", "http://localhost:3001", "http://localhost:5173") // React dev servers
            .AllowAnyMethod()
            .AllowAnyHeader()
            .AllowCredentials());
});

// Register HttpClient for Python microservice
builder.Services.AddHttpClient<PythonMicroserviceClient>();

var app = builder.Build();

// Configure the HTTP request pipeline
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
}

app.UseCors("AllowReactApp");
app.UseHttpsRedirection();

// Health check endpoint
app.MapGet("/api/health", async (PythonMicroserviceClient client) =>
{
    try
    {
        var health = await client.HealthCheckAsync();
        return Results.Ok(new
        {
            dotnetApi = "healthy",
            pythonMicroservice = health.Status,
            vectorStoreChunks = health.VectorStoreChunks,
            modelsLoaded = health.ModelsLoaded
        });
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Python microservice unavailable: {ex.Message}",
            statusCode: 503
        );
    }
})
.WithName("HealthCheck")
.WithTags("System");

// Validate single question
app.MapPost("/api/validate", async (IntentValidationRequest request, PythonMicroserviceClient client) =>
{
    if (string.IsNullOrWhiteSpace(request.Question))
    {
        return Results.BadRequest(new { error = "Question cannot be empty" });
    }

    try
    {
        var result = await client.ValidateIntentAsync(request);
        return Results.Ok(result);
    }
    catch (HttpRequestException ex)
    {
        return Results.Problem(
            detail: $"Failed to communicate with ML service: {ex.Message}",
            statusCode: 503
        );
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Validation failed: {ex.Message}",
            statusCode: 500
        );
    }
})
.WithName("ValidateIntent")
.WithTags("Intent Validation");

// Validate batch of questions
app.MapPost("/api/validate/batch", async (BatchValidationRequest request, PythonMicroserviceClient client) =>
{
    if (request.Questions == null || !request.Questions.Any())
    {
        return Results.BadRequest(new { error = "Questions list cannot be empty" });
    }

    try
    {
        var result = await client.ValidateBatchAsync(request);
        return Results.Ok(result);
    }
    catch (HttpRequestException ex)
    {
        return Results.Problem(
            detail: $"Failed to communicate with ML service: {ex.Message}",
            statusCode: 503
        );
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Batch validation failed: {ex.Message}",
            statusCode: 500
        );
    }
})
.WithName("ValidateBatch")
.WithTags("Intent Validation");

// Get system stats
app.MapGet("/api/stats", async (PythonMicroserviceClient client) =>
{
    try
    {
        var stats = await client.GetStatsAsync();
        return Results.Ok(stats);
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Failed to retrieve stats: {ex.Message}",
            statusCode: 503
        );
    }
})
.WithName("GetStats")
.WithTags("System");

// Get session history
app.MapGet("/api/session/{sessionId}/history", async (string sessionId, PythonMicroserviceClient client) =>
{
    try
    {
        var history = await client.GetSessionHistoryAsync(sessionId);
        return Results.Ok(history);
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Failed to retrieve session history: {ex.Message}",
            statusCode: 503
        );
    }
})
.WithName("GetSessionHistory")
.WithTags("Session Management");

// Clear session
app.MapDelete("/api/session/{sessionId}", async (string sessionId, PythonMicroserviceClient client) =>
{
    try
    {
        await client.ClearSessionAsync(sessionId);
        return Results.Ok(new { status = "success", message = $"Session {sessionId} cleared" });
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Failed to clear session: {ex.Message}",
            statusCode: 503
        );
    }
})
.WithName("ClearSession")
.WithTags("Session Management");

app.Run();

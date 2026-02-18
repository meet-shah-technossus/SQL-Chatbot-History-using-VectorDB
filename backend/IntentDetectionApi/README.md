# .NET Web API - Intent Detection

## Overview
ASP.NET Core Web API that acts as an orchestration layer between the React frontend and Python ML microservice.

## Endpoints

### Health Check
```http
GET /api/health
```

Returns health status of .NET API and Python ML service:
```json
{
  "dotnetApi": "healthy",
  "pythonMicroservice": "healthy",
  "vectorStoreChunks": 28,
  "modelsLoaded": true
}
```

### Validate Intent
```http
POST /api/validate
Content-Type: application/json

{
  "question": "What is the average rating for Brand X?",
  "topK": 5
}
```

Returns validation result:
```json
{
  "status": "valid",
  "intent": "aggregation",
  "confidence": "high",
  "reasoning": "Question requests aggregation metric",
  "userQuestion": "What is the average rating for Brand X?",
  "retrievedChunks": 5,
  "topSources": ["intent_rules/intent_category", "..."]
}
```

### Get Statistics
```http
GET /api/stats
```

## Configuration

Edit `appsettings.json`:
```json
{
  "PythonMicroservice": {
    "BaseUrl": "http://localhost:8000"
  }
}
```

## Running

```bash
cd backend/IntentDetectionApi
dotnet run
```

Default port: **5000**

## Architecture

- **Models/**: Data models (requests/responses)
- **Services/**: `PythonMicroserviceClient` - HTTP client wrapper
- **Program.cs**: Minimal API endpoints

## CORS Configuration

Configured to allow requests from:
- `http://localhost:3000` (React dev server)
- `http://localhost:5173` (Vite alternative port)

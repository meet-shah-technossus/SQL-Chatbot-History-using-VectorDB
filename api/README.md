# Run Python FastAPI Microservice

## Start the service

```bash
cd api
uvicorn python_service:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - Service info
- `GET /health` - Health check
- `POST /api/validate` - Validate single question
- `POST /api/validate/batch` - Validate multiple questions
- `GET /api/stats` - Vector store statistics

## Swagger Documentation

Once running, visit: http://localhost:8000/docs

## Example Request

```bash
curl -X POST "http://localhost:8000/api/validate" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the average rating for Brand X?"}'
```

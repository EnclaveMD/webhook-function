# EnclaveMD Webhook Function - Documentation

## Purpose

The Webhook Function is a serverless Azure Function that provides a simple HTTP endpoint for receiving and logging events from the EnclaveMD system. It's designed to be lightweight, cost-effective, and easy to integrate.

## Role in System

Event logging and notification hub:
- Receives HTTP POST requests with event data
- Logs events with timestamps and metadata
- Provides a foundation for event-driven workflows
- Can be extended for notifications, analytics, or integrations

## Why We Need It

Serverless functions are perfect for event handling:
1. **Cost-effective**: Only pay for actual executions, no idle costs
2. **Scalable**: Automatically scales with load
3. **Simple**: No infrastructure to manage
4. **Fast**: Low latency for event processing
5. **Reliable**: Azure handles availability and redundancy

## Technical Implementation

**Technology Stack:**
- **Platform**: Azure Functions (Python)
- **Runtime**: Python 3.9+
- **Trigger**: HTTP (REST API)
- **Authentication**: Function key (configurable)

**Key Features:**

1. **HTTP Webhook Endpoint**:
   - Route: `/api/webhook`
   - Method: POST
   - Accepts JSON payloads
   - Returns JSON responses

2. **Event Logging**:
   - Logs all events with structured data
   - Includes timestamp, event type, source, and data
   - Uses Azure Functions built-in logging

3. **Error Handling**:
   - Validates JSON payloads
   - Returns appropriate HTTP status codes
   - Logs errors for debugging

## API Specification

### Endpoint

```
POST /api/webhook
```

### Request Body

```json
{
  "eventType": "string",
  "source": "string",
  "data": {
    // Event-specific data
  }
}
```

**Fields:**
- `eventType` (required): Type of event (e.g., "document.processed", "document.uploaded")
- `source` (optional): Source service (e.g., "redaction-service", "document-service")
- `data` (optional): Event-specific data object

### Response

**Success (200 OK):**
```json
{
  "status": "success",
  "message": "Event {eventType} logged successfully",
  "timestamp": "2025-01-15T10:30:00.123456"
}
```

**Error (400 Bad Request):**
```json
{
  "status": "error",
  "message": "Invalid JSON"
}
```

**Error (500 Internal Server Error):**
```json
{
  "status": "error",
  "message": "Error message"
}
```

## Example Use Cases

### 1. Document Processing Complete

When a document finishes processing in the Redaction Service:

```python
requests.post(webhook_url, json={
    "eventType": "document.processed",
    "source": "redaction-service",
    "data": {
        "documentId": 123,
        "userId": 456,
        "filename": "medical-report.pdf",
        "piiCount": 5,
        "status": "ready"
    }
})
```

### 2. Document Uploaded

When a document is uploaded:

```python
requests.post(webhook_url, json={
    "eventType": "document.uploaded",
    "source": "document-service",
    "data": {
        "documentId": 123,
        "userId": 456,
        "filename": "medical-report.pdf",
        "fileSize": 1024000
    }
})
```

### 3. PII Detection Complete

When PII redaction completes:

```python
requests.post(webhook_url, json={
    "eventType": "pii.detected",
    "source": "redaction-service",
    "data": {
        "documentId": 123,
        "piiCount": 5,
        "entities": ["name", "email", "phone"]
    }
})
```

## Deployment

### Prerequisites

- Azure account
- Azure Functions Core Tools
- Azure CLI

### Steps

1. **Create Function App**:
```bash
az functionapp create \
  --resource-group enclavemd-rg \
  --consumption-plan-location westeurope \
  --runtime python \
  --runtime-version 3.9 \
  --functions-version 4 \
  --name enclavemd-webhook-function \
  --storage-account enclavemdstorage
```

2. **Deploy Function**:
```bash
func azure functionapp publish enclavemd-webhook-function
```

3. **Get Function URL**:
```bash
az functionapp function show \
  --resource-group enclavemd-rg \
  --name enclavemd-webhook-function \
  --function-name webhook \
  --query invokeUrlTemplate
```

4. **Set Function Key** (optional, for security):
   - Go to Azure Portal
   - Navigate to Function App → Functions → webhook → Function Keys
   - Copy the default key or create a new one
   - Include in URL: `?code=<key>`

## Integration

### Environment Variables

Add to your service `.env` files:

```bash
WEBHOOK_FUNCTION_URL=https://enclavemd-webhook-function.azurewebsites.net/api/webhook?code=<your-key>
```

### Python Integration Example

```python
import os
import requests
import logging

WEBHOOK_URL = os.getenv("WEBHOOK_FUNCTION_URL")

def notify_webhook(event_type: str, source: str, data: dict):
    """Send event to webhook function"""
    if not WEBHOOK_URL:
        logging.warning("WEBHOOK_FUNCTION_URL not set, skipping webhook")
        return
    
    try:
        response = requests.post(WEBHOOK_URL, json={
            "eventType": event_type,
            "source": source,
            "data": data
        }, timeout=5)
        response.raise_for_status()
        logging.info(f"Webhook notified: {event_type}")
    except Exception as e:
        logging.error(f"Failed to notify webhook: {e}")
```

## Monitoring

### Azure Portal

- View function executions in Azure Portal
- Check Application Insights for logs and metrics
- Monitor execution count, duration, and errors

### Logs

All events are logged to Azure Functions logs:
- Event type and data
- Timestamps
- Errors and exceptions

## Future Enhancements

Potential extensions:

1. **Event Storage**: Store events in Azure Table Storage or Cosmos DB
2. **Notifications**: Send alerts via Azure Service Bus or Event Grid
3. **Analytics**: Aggregate events for dashboards
4. **Workflows**: Trigger Azure Logic Apps workflows
5. **Filtering**: Add event filtering and routing logic

## Cost Analysis

**Azure Functions Consumption Plan:**
- Free tier: 1 million requests/month
- Execution time: ~$0.000016 per GB-second
- Typical usage: <$1/month for thousands of events

**Example:**
- 10,000 events/month
- Average execution: 100ms
- Memory: 128MB
- Cost: **$0** (within free tier)

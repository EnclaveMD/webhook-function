# EnclaveMD Webhook Function

A simple Azure Functions serverless function that receives webhook events via HTTP POST requests and logs them.

## Purpose

This serverless function provides a simple, cost-effective way to handle event notifications from the EnclaveMD system. It's triggered by HTTP requests and can be called when:

- New user accounts are created (sends welcome emails)
- Documents finish processing (status changes to "ready")
- Documents are uploaded
- PII redaction completes
- Any other system event occurs

## Features

- **Simple HTTP webhook receiver** - Accepts POST requests with event data
- **Event logging** - Logs all events with timestamps and metadata
- **Email notifications** - Sends welcome emails when new accounts are created
- **Stateless** - No database required, perfect for serverless
- **Cost-effective** - Only runs when called, no idle costs
- **Easy to extend** - Can be modified to store events, send notifications, etc.

## Quick Start

### Prerequisites

- Azure account with Functions App created
- Azure Functions Core Tools installed
- Python 3.9+ (for local development)

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy example settings:
```bash
cp local.settings.json.example local.settings.json
```

3. Run locally:
```bash
func start
```

The function will be available at: `http://localhost:7071/api/webhook`

### Deploy to Azure

1. Login to Azure:
```bash
az login
```

2. Create a Function App (if not exists):
```bash
az functionapp create \
  --resource-group <your-resource-group> \
  --consumption-plan-location westeurope \
  --runtime python \
  --runtime-version 3.9 \
  --functions-version 4 \
  --name <your-function-app-name> \
  --storage-account <your-storage-account>
```

3. Deploy the function:
```bash
func azure functionapp publish <your-function-app-name>
```

4. Get the function URL:
```bash
az functionapp function show \
  --resource-group <your-resource-group> \
  --name <your-function-app-name> \
  --function-name webhook \
  --query invokeUrlTemplate
```

## Usage

### Example: Call from Redaction Service

After a document is processed, you can call the webhook:

```python
import requests
import os

webhook_url = os.getenv("WEBHOOK_FUNCTION_URL", "https://your-function-app.azurewebsites.net/api/webhook")

# After document processing completes
requests.post(webhook_url, json={
    "eventType": "document.processed",
    "source": "redaction-service",
    "data": {
        "documentId": document_id,
        "userId": user_id,
        "filename": filename,
        "piiCount": result['pii_count'],
        "status": "ready"
    }
})
```

### Example Request

```bash
curl -X POST https://your-function-app.azurewebsites.net/api/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "eventType": "document.processed",
    "source": "redaction-service",
    "data": {
      "documentId": 123,
      "userId": 456,
      "filename": "medical-report.pdf",
      "piiCount": 5,
      "status": "ready"
    }
  }'
```

### Example Response

```json
{
  "status": "success",
  "message": "Event document.processed logged successfully",
  "timestamp": "2025-01-15T10:30:00.123456"
}
```

## Integration with EnclaveMD

To integrate this webhook with your services, add a call after document processing:

1. **In Redaction Service** (`enclavemd-redaction-service/src/main.py`):
   - After line 186 (after `document_redaction_completed` log)
   - Add a webhook call to notify that processing is complete

2. **Environment Variable**:
   - Add `WEBHOOK_FUNCTION_URL` to your service environment variables
   - Set it to your deployed function URL

3. **Account Creation Emails**:
   - The auth service automatically calls the webhook when users register
   - The webhook sends welcome emails via Azure Communication Services
   - See [Email Notifications](#email-notifications) section below

## Email Notifications

The webhook function can send welcome emails when new accounts are created using Azure Communication Services Email.

### Setup Email Functionality

1. **Create Azure Communication Services Resource** (see [DEPLOYMENT.md](DEPLOYMENT.md#email-setup) for details)

2. **Configure Email Domain**:
   - Go to Azure Portal → Communication Services → Your resource
   - Navigate to "Email" section
   - Add an Azure Managed Domain or connect a custom domain
   - Note the sender email address

3. **Configure Function App Settings**:
   - Set `AZURE_COMMUNICATION_CONNECTION_STRING` in Function App application settings
   - Optionally set `AZURE_COMMUNICATION_SENDER_EMAIL` (defaults to `DoNotReply@azurecomm.net`)

4. **Automated Setup**:
   ```bash
   ./deploy-email-setup.sh
   ```

### Testing Email Functionality

Use the test script to verify email sending:

```bash
./test-email.sh
```

Or manually test with curl:

```bash
curl -X POST "https://your-function-app.azurewebsites.net/api/webhook?code=<key>" \
  -H "Content-Type: application/json" \
  -d '{
    "eventType": "account.created",
    "source": "test",
    "data": {
      "userId": 123,
      "email": "test@example.com",
      "fullName": "Test User"
    }
  }'
```

### Email Template

The welcome email template is defined in `email_templates.py` and includes:
- Personalized greeting with user's name
- Account confirmation message
- Information about EnclaveMD features
- Professional HTML and plain text versions

### Troubleshooting Email Issues

- **Email not sent**: Check Function App logs for errors
- **Connection string missing**: Verify `AZURE_COMMUNICATION_CONNECTION_STRING` is set
- **Domain not configured**: Ensure email domain is set up in Communication Services
- **Email in spam**: Check sender reputation and domain configuration

## Extending the Function

The function can be easily extended to:

- **Store events** in Azure Table Storage or Cosmos DB
- **Send notifications** via Azure Service Bus or Event Grid
- **Trigger workflows** in Azure Logic Apps
- **Send alerts** to monitoring systems
- **Aggregate metrics** for analytics
- **Send different email types** (password reset, notifications, etc.)

## Cost

**Azure Functions Consumption Plan:**
- First 1 million requests/month: Free
- After that: ~$0.20 per million requests
- Execution time: ~$0.000016 per GB-second

**Azure Communication Services Email:**
- Free tier: 50,000 emails/month
- After that: ~$0.0001 per email

For typical usage (thousands of events and emails per month), this is essentially **$0/month**.

## Security

- The function uses `FUNCTION` auth level by default
- You can set a function key in Azure Portal
- Include the key in the URL: `?code=<function-key>`
- For production, consider using Managed Identity or Key Vault

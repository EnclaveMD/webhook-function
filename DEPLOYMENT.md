# Deployment Guide - Webhook Function

Quick guide to deploy the webhook function to Azure.

## Prerequisites

1. **Azure Account** with active subscription
2. **Azure CLI** installed and logged in
3. **Azure Functions Core Tools** installed
4. **Python 3.9+** (for local testing)

**Important Note:** Python Azure Functions require Linux OS. When creating the Function App, you must include `--os-type Linux` flag. Python runtime is not supported on Windows for Azure Functions.

### Install Azure Functions Core Tools

**macOS/Linux:**
```bash
brew tap azure/functions
brew install azure-functions-core-tools@4
```

**Or via npm:**
```bash
npm install -g azure-functions-core-tools@4 --unsafe-perm true
```

## Step 1: Login to Azure

```bash
az login
az account set --subscription <your-subscription-id>
```

## Step 2: Create Resource Group (if needed)

```bash
az group create \
  --name enclavemd \
  --location italynorth
```

**Note:** Make sure to use the same resource group name (`enclavemd`) and location (`italynorth`) consistently throughout all steps.

## Step 3: Create Storage Account (if needed)

First, check if a storage account already exists in your resource group:

```bash
# List all storage accounts in the resource group
az storage account list \
  --resource-group enclavemd \
  --query "[].{Name:name, Location:location, ResourceGroup:resourceGroup}" \
  --output table
```

If no storage account exists or you need to create a new one:

```bash
az storage account create \
  --name enclavemdstorage \
  --resource-group enclavemd \
  --location italynorth \
  --sku Standard_LRS
```

**Note:** Storage account names must be globally unique (3-24 characters, lowercase letters and numbers only). If `enclavemdstorage` is taken, choose a different name and update the Function App creation command accordingly.

## Step 4: Register Required Resource Providers

Before creating the Function App, register the required Azure resource providers:

```bash
# Register Microsoft.Web provider (required for Function Apps)
az provider register --namespace Microsoft.Web --wait

# Also register Microsoft.Storage if not already registered
az provider register --namespace Microsoft.Storage --wait

# Check registration status
az provider show --namespace Microsoft.Web --query "registrationState"
```

**Note:** The `--wait` flag will wait for registration to complete. This may take a few minutes.

## Step 5: Create Function App

```bash
az functionapp create \
  --resource-group enclavemd \
  --flexconsumption-location italynorth \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name enclavemd-webhook-function \
  --storage-account enclavemdstorage \
  --os-type Linux
```

**Note:** 
- Function app name must be globally unique. Adjust if needed.
- **Important:** Python functions require Linux OS (`--os-type Linux`). This is required because Python runtime is not supported on Windows for Azure Functions.
- **Recommended: Use Python 3.11** - It has better `grpcio` wheel support, avoiding compilation issues. Python 3.12 may require building `grpcio` from source which can fail.
- **IMPORTANT**: For Flex Consumption plans, Python version **cannot be changed** after creation. Choose carefully!
- To check supported Python runtime versions: `az functionapp list-runtimes --os-type Linux --query "[?runtime=='python'].version" -o table`
- Common supported versions: 3.9, 3.10, 3.11, 3.12

## Step 6: Configure Function App Settings

**Before deploying, configure dependency isolation to prevent grpcio conflicts:**

```bash
# Enable dependency isolation (prevents conflicts with Azure Functions worker's grpcio)
az functionapp config appsettings set \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --settings PYTHON_ISOLATE_WORKER_DEPENDENCIES=1
```

**This setting is critical for packages like `grpcio` that may conflict with the worker's internal dependencies.**

## Step 7: Deploy Function

**Before deploying, ensure you have a `local.settings.json` file (copy from example if needed):**

```bash
cd enclavemd-webhook-function

# Copy example settings if local.settings.json doesn't exist
cp local.settings.json.example local.settings.json
```

**Note on Local Testing:**
- You don't need to install all dependencies locally (especially `grpcio` which requires compilation)
- For local testing, install minimal dependencies: `pip install azure-functions azure-communication-email`
- Azure will install all dependencies from `requirements.txt` during remote build
- See `requirements-local.txt` for minimal local testing dependencies

**Deploy the function (try these methods in order):**

**Method 1: Remote Build (Recommended - Try First):**
```bash
# Azure handles compilation on their servers
func azure functionapp publish enclavemd-webhook-function --python --build remote
```

**Method 2: Build Native Dependencies Locally (If Method 1 fails):**
```bash
# Build native dependencies locally in Docker, then deploy
# Requires Docker to be installed and running
func azure functionapp publish enclavemd-webhook-function --python --build-native-deps
```

**Method 3: Standard Deployment (Last Resort):**
```bash
# May fail with grpcio build errors if wheels aren't available
func azure functionapp publish enclavemd-webhook-function --python
```

**Deployment Time:**
- First deployment: **5-15 minutes** (installs dependencies, builds, deploys)
- Subsequent deployments: **2-5 minutes** (usually faster)
- The process includes: uploading code, installing Python packages from `requirements.txt`, building, and activating

**Monitor Deployment Status:**

**Option 1: Watch deployment in terminal**
- The `func azure functionapp publish` command will show progress in the terminal
- Look for messages like "Uploading package...", "Installing dependencies...", "Deployment successful"

**Option 2: Check in Azure Portal**
1. Go to Azure Portal → Function App → `enclavemd-webhook-function`
2. Click **Deployment Center** (or **Deployment** in left menu)
3. View deployment history and status
4. Check **Logs** tab for detailed deployment logs

**Option 3: Check via Azure CLI**
```bash
# Check deployment status
az functionapp deployment list-publishing-profiles \
  --resource-group enclavemd \
  --name enclavemd-webhook-function

# View recent deployments
az functionapp deployment source show \
  --resource-group enclavemd \
  --name enclavemd-webhook-function
```

**Option 4: Check Function App logs**
```bash
# Stream live logs (will show deployment progress)
az functionapp log tail \
  --resource-group enclavemd \
  --name enclavemd-webhook-function
```

**Verify Deployment Completed:**
```bash
# List functions to verify deployment
az functionapp function list \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --output table
```

**If deployment seems stuck:**
- Wait at least 10-15 minutes for first deployment
- Check the terminal for error messages
- Try `Ctrl+C` to cancel and redeploy with verbose output: `func azure functionapp publish enclavemd-webhook-function --python --verbose`
- Check Azure Portal → Function App → Deployment Center for errors

**Alternative deployment method:**
```bash
# Deploy with remote build (sometimes faster)
func azure functionapp publish enclavemd-webhook-function --python --build remote
```

**Note:** The `--python` flag explicitly tells Azure Functions Core Tools that this is a Python project. The `--build remote` flag builds the function remotely on Azure, which can help avoid local environment issues.

## Step 7: Get Function URL and Key

**First, list all functions in your Function App to find the correct function name:**

```bash
# List all functions in the Function App
az functionapp function list \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --query "[].{Name:name, Language:language}" \
  --output table
```

**Or check in Azure Portal:**
1. Go to Azure Portal → Function App → `enclavemd-webhook-function`
2. Click on "Functions" in the left menu
3. You'll see the list of deployed functions

**Once you know the function name (usually `webhook`), get the Function URL:**

```bash
az functionapp function show \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --function-name webhook \
  --query invokeUrlTemplate \
  --output tsv
```

**Get Function Key:**

```bash
az functionapp function keys list \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --function-name webhook \
  --query "default" \
  --output tsv
```

**Note:** The function name should match the route name in your `function_app.py` file. In our case, it's `webhook` (from `@app.route(route="webhook", ...)`).

### Full URL with Key:
```bash
# First, list functions to confirm the function name
az functionapp function list \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --query "[].name" \
  --output tsv

# Then get URL and key (replace 'webhook' with actual function name if different)
FUNCTION_NAME="webhook"  # Update this if your function has a different name

FUNCTION_URL=$(az functionapp function show \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --function-name $FUNCTION_NAME \
  --query invokeUrlTemplate \
  --output tsv)

FUNCTION_KEY=$(az functionapp function keys list \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --function-name $FUNCTION_NAME \
  --query "default" \
  --output tsv)

echo "$FUNCTION_URL?code=$FUNCTION_KEY"
```

## Step 8: Test the Function

```bash
curl -X POST "https://enclavemd-webhook-function.azurewebsites.net/api/webhook?code=<your-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "eventType": "test.event",
    "source": "test",
    "data": {
      "message": "Hello from webhook!"
    }
  }'
```

Expected response:
```json
{
  "status": "success",
  "message": "Event test.event logged successfully",
  "timestamp": "2025-01-15T10:30:00.123456"
}
```

## Step 9: Configure Environment Variables

Add the webhook URL to your EnclaveMD services:

```bash
# In your service .env files or Kubernetes ConfigMap
WEBHOOK_FUNCTION_URL=https://enclavemd-webhook-function.azurewebsites.net/api/webhook?code=<your-key>
```

## Email Setup

To enable email notifications for account creation, you need to set up Azure Communication Services.

### Option 1: Automated Setup (Recommended)

Use the deployment script to automate the setup:

```bash
cd enclavemd-webhook-function
./deploy-email-setup.sh
```

The script will:
- Create Azure Communication Services resource (if needed)
- Retrieve connection string
- Configure Function App application settings
- Deploy function code

### Option 2: Manual Setup

#### Step 1: Create Azure Communication Services Resource

1. Go to Azure Portal → Create Resource
2. Search for "Azure Communication Services"
3. Create new resource:
   - **Resource Group**: `enclavemd` (or your existing group)
   - **Name**: `enclavemd-communication` (must be globally unique)
   - **Location**: Same as Function App (e.g., `italynorth`)
   - **Data Location**: Same region
4. Wait for deployment to complete

#### Step 2: Configure Email Domain

1. In Communication Services resource → **Email** section
2. Click **Add Domain** or **Connect Domain**
3. Choose one:
   - **Azure Managed Domain** (quick start, uses `@azurecomm.net`)
   - **Custom Domain** (requires DNS verification)
4. For quick start, use Azure Managed Domain
5. Note the sender email address (e.g., `DoNotReply@<your-domain>.azurecomm.net`)

#### Step 3: Get Connection String

1. In Communication Services → **Keys** section
2. Copy the **Connection String** (format: `endpoint=https://...;accesskey=...`)

#### Step 4: Configure Function App Settings

```bash
# Set connection string
az functionapp config appsettings set \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --settings "AZURE_COMMUNICATION_CONNECTION_STRING=<your-connection-string>"

# Optionally set sender email (defaults to DoNotReply@azurecomm.net)
az functionapp config appsettings set \
  --resource-group enclavemd \
  --name enclavemd-webhook-function \
  --settings "AZURE_COMMUNICATION_SENDER_EMAIL=DoNotReply@<your-domain>.azurecomm.net"
```

#### Step 5: Test Email Functionality

```bash
./test-email.sh
```

Or manually:

```bash
curl -X POST "https://enclavemd-webhook-function.azurewebsites.net/api/webhook?code=<key>" \
  -H "Content-Type: application/json" \
  -d '{
    "eventType": "account.created",
    "source": "test",
    "data": {
      "userId": 123,
      "email": "your-test-email@example.com",
      "fullName": "Test User"
    }
  }'
```

## Local Development

### Run Locally

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy settings:
```bash
cp local.settings.json.example local.settings.json
```

3. Start function:
```bash
func start
```

4. Test locally:
```bash
curl -X POST http://localhost:7071/api/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "eventType": "test.event",
    "source": "local-test",
    "data": {"message": "test"}
  }'
```

## Monitoring

### View Logs

```bash
az functionapp log tail \
  --resource-group enclavemd \
  --name enclavemd-webhook-function
```

### View in Azure Portal

1. Go to Azure Portal
2. Navigate to your Function App
3. Click "Functions" → "webhook" → "Monitor"
4. View execution logs and metrics

## Troubleshooting

### Function not found
- Ensure function is deployed: `func azure functionapp publish <app-name>`
- Check function name matches: `webhook`

### 401 Unauthorized
- Verify function key is included in URL
- Check key hasn't been regenerated

### 500 Internal Server Error
- Check Azure Portal logs for errors
- Verify Python runtime version (3.9+)
- Check function code syntax

### Missing Subscription Registration Error
- **Error**: "The subscription is not registered to use namespace 'Microsoft.Web'"
- **Solution**: Register the required resource provider:
  ```bash
  az provider register --namespace Microsoft.Web --wait
  ```
- This is common with new subscriptions, especially student subscriptions
- Registration may take a few minutes (the `--wait` flag will wait for completion)
- Check status: `az provider show --namespace Microsoft.Web --query "registrationState"`

### Python Runtime Not Supported Error
- **Error**: "Runtime python not supported for os windows"
- **Solution**: Add `--os-type Linux` flag when creating the Function App
- Python Azure Functions require Linux OS, not Windows
- If you already created the Function App on Windows, delete it and recreate with `--os-type Linux`
- **Note**: Python 3.14 doesn't exist - use 3.12 or earlier (3.9, 3.10, 3.11, or 3.12)

### grpcio Build Error (Remote Build Failing)
- **Error**: "ERROR: Could not build wheels for grpcio, grpcio-tools" even with `--build remote` or `--build-native-deps`
- **Cause**: 
  - `grpcio` requires native C/C++ compilation and build environments may be missing tools (gcc, g++, python-dev, etc.)
  - Python 3.12 may not have pre-built `grpcio` wheels, forcing source compilation
  - The Docker image used by `--build-native-deps` may lack necessary build dependencies
  - Version conflicts between your `grpcio` and the Azure Functions worker's internal `grpcio`
  
- **Solution** (try in this order - **Solution #2 is usually the fastest fix**):

  **1. Enable Dependency Isolation (CRITICAL - Try This First!):**
  
  This prevents conflicts between your `grpcio` version and the worker's internal version:
  ```bash
  az functionapp config appsettings set \
    --resource-group enclavemd \
    --name enclavemd-webhook-function \
    --settings PYTHON_ISOLATE_WORKER_DEPENDENCIES=1
  ```
  
  Then retry deployment:
  ```bash
  func azure functionapp publish enclavemd-webhook-function --python --build remote
  ```
  
  **2. Recreate Function App with Python 3.11 (EASIEST FIX - Recommended!):**
  
  **IMPORTANT**: For Flex Consumption plans, Python version **cannot be changed** after creation. 
  You must delete and recreate the Function App with Python 3.11:
  
  ```bash
  # Step 1: Note your current app settings (connection strings, etc.)
  az functionapp config appsettings list \
    --resource-group enclavemd \
    --name enclavemd-webhook-function \
    --output table
  
  # Step 2: Delete the existing Function App (keeps storage account and other resources)
  az functionapp delete \
    --resource-group enclavemd \
    --name enclavemd-webhook-function
  
  # Step 3: Recreate with Python 3.11
  az functionapp create \
    --resource-group enclavemd \
    --flexconsumption-location italynorth \
    --runtime python \
    --runtime-version 3.11 \
    --functions-version 4 \
    --name enclavemd-webhook-function \
    --storage-account enclavemdstorage \
    --os-type Linux
  
  # Step 4: Restore app settings (including dependency isolation)
  az functionapp config appsettings set \
    --resource-group enclavemd \
    --name enclavemd-webhook-function \
    --settings \
      PYTHON_ISOLATE_WORKER_DEPENDENCIES=1 \
      AZURE_COMMUNICATION_CONNECTION_STRING="<your-connection-string>" \
      AZURE_COMMUNICATION_SENDER_EMAIL="<your-sender-email>"
  
  # Step 5: Deploy with remote build (should use pre-built wheels now)
  cd enclavemd-webhook-function
  func azure functionapp publish enclavemd-webhook-function --python --build remote
  ```
  
  **Why this works**: Python 3.11 has mature `grpcio` wheel support, so pip can download pre-built binaries instead of compiling from source. Flex Consumption plans lock the Python version at creation, so recreation is necessary.
  
  **3. Build Native Dependencies Locally with Build Tools (If you must keep Python 3.12):**
  
  **IMPORTANT**: The default Docker image used by `--build-native-deps` may lack build tools. 
  Use the provided script that uses a Docker image with all build dependencies:
  
  ```bash
  cd enclavemd-webhook-function
  
  # Use the build script (installs all build tools in Docker)
  ./build-packages.sh
  
  # Then deploy without building (uses pre-built packages)
  func azure functionapp publish enclavemd-webhook-function --python --no-build
  ```
  
  **Or manually with Docker:**
  ```bash
  cd enclavemd-webhook-function
  mkdir -p .python_packages/lib/site-packages
  
  # Build in Docker container with all build tools
  docker run --rm \
    -v "$PWD":/var/task \
    -w /var/task \
    python:3.12-slim \
    bash -c "
      apt-get update && \
      apt-get install -y gcc g++ make libc6-dev python3-dev && \
      pip install --no-cache-dir -r requirements.txt -t .python_packages/lib/site-packages
    "
  
  # Deploy without building
  func azure functionapp publish enclavemd-webhook-function --python --no-build
  ```
  
  **Note**: This requires Docker to be installed and running on your machine.
  
  **4. Verify Python Version Compatibility:**
  
  Check if your Python version has pre-built `grpcio` wheels:
  ```bash
  # Check Function App Python version
  az functionapp config show \
    --resource-group enclavemd \
    --name enclavemd-webhook-function \
    --query "linuxFxVersion"
  ```
  
  **5. Manual Local Build + Deploy (Advanced - Use if #3 fails):**
  
  If you have a Linux environment (or Docker), build packages locally:
  ```bash
  cd enclavemd-webhook-function
  
  # Create packages directory
  mkdir -p .python_packages/lib/site-packages
  
  # Build in Docker container (ensures Linux compatibility)
  docker run --rm -v "$PWD":/var/task \
    -w /var/task \
    lambci/lambda:build-python3.12 \
    pip install -r requirements.txt -t .python_packages/lib/site-packages
  
  # Deploy without building (use pre-built packages)
  func azure functionapp publish enclavemd-webhook-function --python --no-build
  ```
  
  **5. Check Azure Portal Deployment Logs:**
  
  For detailed error messages:
  - Go to Azure Portal → Function App → `enclavemd-webhook-function`
  - Click **Deployment Center** → **Logs** tab
  - Look for specific build errors or missing dependencies
  
  **Important Notes:**
  - **DO NOT** pin `grpcio` versions in `requirements.txt` - let `azure-functions-worker` manage it
  - **DO** set `PYTHON_ISOLATE_WORKER_DEPENDENCIES=1` to prevent version conflicts
  - Remote build is recommended, but if it fails, `--build-native-deps` is the next best option
  - If all else fails, consider using a custom Docker container deployment (see Azure Functions custom containers documentation)

### Deployment Taking Too Long / Stuck
- **Issue**: Deployment hangs at "Uploading" or "Deployment in progress" for 30+ minutes
- **Normal Behavior**: 
  - First deployment: 5-15 minutes (installing dependencies, building)
  - Subsequent deployments: 2-5 minutes
- **If Deployment is Stuck (30+ minutes)**:
  1. **Cancel the deployment** (Ctrl+C in terminal)
  
  2. **Check actual deployment status in Azure Portal**:
     - Go to Azure Portal → Function App → `enclavemd-webhook-function`
     - Click **Deployment Center (or Deployment)** in left menu
     - Check **Logs** tab for actual deployment status
     - Look for errors or completion status
  
  3. **Check Function App state**:
     ```bash
     az functionapp show \
       --resource-group enclavemd \
       --name enclavemd-webhook-function \
       --query "{State:state, Status:availabilityState, Kind:kind}" \
       --output table
     ```
  
  4. **Check if functions are actually deployed**:
     ```bash
     az functionapp function list \
       --resource-group enclavemd \
       --name enclavemd-webhook-function \
       --output table
     ```
     If you see `webhook` function listed, deployment actually succeeded despite CLI hanging!
  
  5. **Check deployment logs via CLI**:
     ```bash
     az functionapp deployment source show \
       --resource-group enclavemd \
       --name enclavemd-webhook-function
     ```
  
  6. **If deployment actually failed, try again with verbose output**:
     ```bash
     func azure functionapp publish enclavemd-webhook-function --python --build remote --verbose
     ```
  
  7. **Alternative: Try without remote build** (sometimes faster):
     ```bash
     func azure functionapp publish enclavemd-webhook-function --python
     ```
  
  8. **Check for network/firewall issues**:
     - Ensure you have stable internet connection
     - Check if corporate firewall is blocking Azure endpoints
     - Try from a different network if possible
  
  **Common Causes:**
  - CLI lost connection but deployment continued on Azure (check Portal!)
  - Network timeout during upload
  - Function App in bad state (may need restart)
  - Build process actually failed but CLI didn't show error

### Worker Runtime Cannot Be 'None' Error
- **Error**: "Worker runtime cannot be 'None'. Please set a valid runtime" or "Can't determine project language from files"
- **Cause**: Azure Functions Core Tools can't detect the project language automatically
- **Solution**:
  1. Make sure you're in the function app directory: `cd enclavemd-webhook-function`
  2. Explicitly specify Python: `func azure functionapp publish enclavemd-webhook-function --python`
  3. If that doesn't work, try: `func azure functionapp publish enclavemd-webhook-function --python --build remote`
  4. Ensure `function_app.py` exists in the root directory
  5. Ensure `requirements.txt` exists with dependencies
  6. Check that `host.json` is present and valid

### Function Keys Not Found Error
- **Error**: "Error retrieving function keys" or "NotFound"
- **Possible Causes**:
  - Function name doesn't match (you used `enclavemd-webhook-function` instead of the actual function name)
  - Function wasn't deployed successfully
  - Function doesn't exist yet
- **Solution**:
  1. List all functions: `az functionapp function list --resource-group enclavemd --name enclavemd-webhook-function --output table`
  2. Check the function name in Azure Portal → Function App → Functions
  3. The function name should be `webhook` (from the route in `function_app.py`)
  4. Use the correct function name: `--function-name webhook` (not `--function-name enclavemd-webhook-function`)
  5. If no functions appear, redeploy: `func azure functionapp publish enclavemd-webhook-function --python`

### Storage Account Not Found Error
- **Error**: "The Resource 'Microsoft.Storage/storageAccounts/...' under resource group '...' was not found"
- **Solution**: 
  1. Check if storage account exists: `az storage account list --resource-group enclavemd --output table`
  2. If it doesn't exist, create it: `az storage account create --name <name> --resource-group enclavemd --location italynorth --sku Standard_LRS`
  3. Storage account names must be globally unique (3-24 chars, lowercase letters and numbers only)
  4. Make sure the storage account name in the Function App creation command matches an existing storage account

### Timeout Issues
- Increase function timeout in `host.json`
- Check network connectivity
- Verify function app is running

### Email Not Sending
- Verify `AZURE_COMMUNICATION_CONNECTION_STRING` is set in Function App settings
- Check that email domain is configured in Communication Services
- Review Function App logs for email-related errors
- Ensure sender email address is valid and verified
- Check spam folder - emails may be filtered initially

### Serialization Error: "System.Reflection.MethodBase" / "TargetSite"
- **Error**: "Serialization and deserialization of 'System.Reflection.MethodBase' instances is not supported. Path: $.TargetSite"
- **What it means**: This is a **secondary error** that masks the real problem. Azure is trying to serialize an exception for logging, but fails because it can't serialize the `TargetSite` property.
- **The real issue**: Something is failing during deployment/startup (import error, missing dependency, syntax error, etc.), and Azure's error handling is trying to log it but failing.
  
- **Solution** (try in order):
  
  **1. Check Azure Portal Logs for the REAL Error:**
  ```bash
  # View live logs
  az functionapp log tail \
    --resource-group enclavemd \
    --name enclavemd-webhook-function
  
  # Or check in Azure Portal:
  # Function App → Log stream (for live logs)
  # Function App → Monitoring → Logs (for historical logs)
  # Function App → Deployment Center → Logs (for deployment errors)
  ```
  Look for errors **before** the serialization error - that's the real issue!
  
  **2. Test Function Locally First:**
  ```bash
  cd enclavemd-webhook-function
  
  # Install dependencies locally
  pip install -r requirements.txt
  
  # Test that imports work
  python -c "from function_app import app; print('Imports OK')"
  
  # Run locally
  func start
  ```
  If it fails locally, fix that issue first.
  
  **3. Check for Common Issues:**
  - **Missing dependencies**: Ensure all packages in `requirements.txt` are installable
  - **Import errors**: Check that `email_templates.py` is in the same directory as `function_app.py`
  - **Syntax errors**: Run `python -m py_compile function_app.py email_templates.py` to check for syntax errors
  - **Missing app settings**: Ensure `PYTHON_ISOLATE_WORKER_DEPENDENCIES=1` is set
  
  **4. Check Deployment Logs:**
  ```bash
  # View deployment logs
  az functionapp deployment source show \
    --resource-group enclavemd \
    --name enclavemd-webhook-function
  ```
  
  **5. Try Minimal Deployment:**
  Temporarily comment out email functionality and deploy a minimal version to isolate the issue:
  ```python
  # In function_app.py, temporarily comment out:
  # from azure.communication.email import EmailClient
  # from email_templates import ...
  # And the send_welcome_email function
  ```
  If minimal version works, the issue is in email-related code or dependencies.
  
  **6. Check Function App Status:**
  ```bash
  az functionapp show \
    --resource-group enclavemd \
    --name enclavemd-webhook-function \
    --query "{State:state, Status:availabilityState, Kind:kind}" \
    --output table
  ```
  
  **Common Real Errors (that get masked):**
  - Import error: `ModuleNotFoundError` or `ImportError`
  - Missing dependency: Package not installed or wrong version
  - Syntax error: Python syntax issue
  - Configuration error: Missing required app settings
  - Runtime mismatch: Python version incompatibility

## Cleanup

To delete the function app:

```bash
az functionapp delete \
  --resource-group enclavemd \
  --name enclavemd-webhook-function
```

## Cost Estimation

**Azure Functions Consumption Plan:**
- Free tier: 1 million requests/month
- Execution: ~$0.000016 per GB-second
- Typical usage: **$0/month** for thousands of events

**Azure Communication Services Email:**
- Free tier: 50,000 emails/month
- After that: ~$0.0001 per email
- Typical usage: **$0/month** for thousands of emails

**Example Monthly Cost:**
- 10,000 webhook events/month
- 10,000 welcome emails/month
- 100ms average execution
- 128MB memory
- **Total Cost: $0** (within free tiers)

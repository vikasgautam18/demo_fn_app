# Azure Python Function App - Deployment Guide

## Prerequisites
- Python 3.11 or higher
- Azure CLI installed (`az` command)
- Azure Functions Core Tools (`func` command)
- An Azure subscription

## Local Development

### 1. Set Up the Environment

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Local Settings

Edit `local.settings.json` with your Azure Storage connection string:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "DefaultEndpointsProtocol=https;AccountName=<storage_account>;AccountKey=<account_key>;EndpointSuffix=core.windows.net",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "FUNCTIONS_WORKER_RUNTIME_VERSION": "3.11"
  }
}
```

### 3. Test Locally

**Option A: Using Python test script (no func CLI required)**

```bash
# Run the test script
python3 test_function.py
```

This will run unit tests that verify your function works correctly without needing the Azure Functions Core Tools.

**Option B: Using Azure Functions Core Tools (if available)**

```bash
# Start the function app locally
func start

# In another terminal, test the HTTP trigger
curl -X POST http://localhost:7071/api/http_post_trigger \
  -H "Content-Type: application/json" \
  -d '{
    "target_url": "https://httpbin.org/post",
    "title": "Hello from Azure Function",
    "description": "This is a test issue"
  }'
```

**Option C: Manual testing**

```bash
# Activate virtual environment
source fnenv/bin/activate  # or: source venv/bin/activate

# Run Python and test directly
python3 -c "
from function_app import http_post_trigger
import json

class MockRequest:
    def get_json(self):
        return {
            'target_url': 'https://httpbin.org/post',
            'title': 'Test Issue',
            'description': 'This is a test'
        }

response = http_post_trigger(MockRequest())
print(f'Status: {response.status_code}')
print(f'Response: {response.get_body().decode()}')
"
```

## Azure Deployment

### 1. Create Required Resources

```bash
# Login to Azure
az login

# Create a resource group in Central India
az group create --name myResourceGroup --location centralindia

# Create a storage account (required for function app) in Central India
az storage account create \
  --name mystorageaccount \
  --resource-group myResourceGroup \
  --location centralindia \
  --sku Standard_LRS

# Create an Application Insights instance (optional, but recommended) in Central India
az monitor app-insights component create \
  --app myAppInsights \
  --resource-group myResourceGroup \
  --location centralindia
```

### 2. Deploy the Function App

```bash
# Create the function app in Central India
az functionapp create \
  --resource-group myResourceGroup \
  --consumption-plan-location centralindia \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name myFunctionApp \
  --storage-account mystorageaccount \
  --os-type Linux

# Deploy your code
func azure functionapp publish myFunctionApp
```

### 3. Configure Application Insights (Optional)

To enable monitoring and logging for your deployed function:

```bash
# Get the Application Insights instrumentation key
APPINSIGHTS_KEY=$(az monitor app-insights component show \
  --app myAppInsights \
  --resource-group myResourceGroup \
  --query instrumentationKey -o tsv)

# Enable Application Insights for your function app
az functionapp config appsettings set \
  --name myFunctionApp \
  --resource-group myResourceGroup \
  --settings APPINSIGHTS_INSTRUMENTATION_KEY="$APPINSIGHTS_KEY"
```

**Note:** This step is optional. The function will work without Application Insights, but it provides valuable monitoring, performance metrics, and logging capabilities.

### 4. Test Your Deployed Function

```bash
# Get the function URL
FUNCTION_URL=$(az functionapp function show \
  --name myFunctionApp \
  --function-name http_post_trigger \
  --resource-group myResourceGroup \
  --query "invokeUrlTemplate" -o tsv)

# Test the function
curl -X POST "$FUNCTION_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "target_url": "https://httpbin.org/post",
    "title": "Test Issue",
    "description": "This is a test issue"
  }'
```

## Advanced Configuration

### Using Authentication

If your target URL requires authentication:

```python
# In function_app.py
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {os.getenv('AUTH_TOKEN')}"
}
response = requests.post(target_url, json=data, headers=headers, timeout=30)
```

### Using Managed Identity

Set up managed identity for your function app:

```bash
# Enable managed identity
az functionapp identity assign \
  --name myFunctionApp \
  --resource-group myResourceGroup

# Grant permissions (example for Storage)
PRINCIPAL_ID=$(az functionapp identity show \
  --name myFunctionApp \
  --resource-group myResourceGroup \
  --query principalId -o tsv)

az role assignment create \
  --assignee $PRINCIPAL_ID \
  --role "Storage Blob Data Contributor" \
  --scope /subscriptions/<subscription-id>/resourceGroups/myResourceGroup
```

### Monitoring and Logs

View logs from deployed function:

```bash
# Stream logs in real-time
az functionapp log tail --name myFunctionApp --resource-group myResourceGroup

# Or use Azure Monitor/Application Insights
az monitor app-insights metrics show \
  --app myAppInsights \
  --resource-group myResourceGroup
```

## Clean Up

```bash
# Delete the resource group (removes all resources)
az group delete --name myResourceGroup --yes
```

## Troubleshooting

- **502 Bad Gateway**: Check if the target URL is accessible from Azure
- **Timeout**: Increase timeout in requests.post() or check network connectivity
- **401/403**: Verify authentication headers and permissions
- **View detailed logs**: Enable Application Insights and check logs in Azure Portal

### Installing Azure Functions Core Tools

If you encounter issues installing the `func` command:

**Option 1: Use npm (user-local installation)**
```bash
npm install --prefix ~/.local azure-functions-core-tools@4
export PATH="$HOME/.local/bin:$PATH"
```

**Option 2: Use Docker**
```bash
docker run -p 7071:7071 -v $PWD:/workspace mcr.microsoft.com/azure-functions/python:4-python3.11
```

**Option 3: Skip the func CLI and use test_function.py**
The `test_function.py` script allows you to test your function without installing the CLI tools.

**Linux-specific**: If using apt on Ubuntu/Debian, you may need sudo privileges:
```bash
curl https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/microsoft.gpg > /dev/null
sudo sh -c 'echo "deb [arch=amd64] https://packages.microsoft.com/repos/microsoft-ubuntu-$(lsb_release -cs)-prod $(lsb_release -cs) main" > /etc/apt/sources.list.d/dotnet-prod.list'
sudo apt update
sudo apt install azure-functions-core-tools-4
```

For more information, see:
- [Azure Functions Python Developer Guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)
- [Azure Functions HTTP Trigger](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-http-webhook)

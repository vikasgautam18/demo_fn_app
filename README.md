# Azure Python Function App - HTTP POST Trigger

An Azure Function App written in Python that makes HTTP POST requests to external web applications on demand.

## Quick Start

```bash
# Install dependencies
python3 -m venv venv
source venv/bin/activate  # or: fnenv/bin/activate
pip install -r requirements.txt

# Test locally
python3 test_function.py

# Deploy to Azure
func azure functionapp publish <your-function-app-name>
```

## Function Overview

### `http_post_trigger` - HTTP Trigger

Receives HTTP requests and forwards them as POST requests to a target URL.

**Request Format:**
```json
{
  "target_url": "https://api.example.com/endpoint",
  "title": "Issue Title",
  "description": "Issue Description"
}
```

**Response Format:**
```json
{
  "status": "success",
  "requested_url": "https://api.example.com/endpoint",
  "request_data": {
    "title": "Issue Title",
    "description": "Issue Description"
  },
  "target_status_code": 200,
  "target_response": { /* response from target */ }
}
```

## Testing

Run the included test suite:
```bash
python3 test_function.py
```

This will test:
- ✓ Valid POST requests to external APIs
- ✓ Error handling for missing target_url
- ✓ Invalid JSON validation

## Documentation

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for complete deployment instructions.

## Technologies

- Python 3.11
- Azure Functions
- Requests library

import azure.functions as func
import requests
import logging
import json

app = func.FunctionApp()

# Configure logging
logger = logging.getLogger("azure.functions")
logger.setLevel(logging.INFO)

@app.route(route="http_post_trigger")
def http_post_trigger(req):
    """
    Azure Function that receives an HTTP request and makes a POST call to another web app.
    
    Expected request body:
    {
        "target_url": "https://example.com/api/endpoint",
        "title": "Issue Title",
        "description": "Issue Description"
    }
    """
    logger.info("HTTP POST trigger function started")
    
    try:
        # Parse the incoming request
        req_body = req.get_json()
        target_url = req_body.get("target_url")
        title = req_body.get("title")
        description = req_body.get("description")
        
        if not target_url:
            return func.HttpResponse(
                json.dumps({"error": "target_url is required"}),
                status_code=400,
                mimetype="application/json"
            )
        
        if not title:
            return func.HttpResponse(
                json.dumps({"error": "title is required"}),
                status_code=400,
                mimetype="application/json"
            )
        
        if not description:
            return func.HttpResponse(
                json.dumps({"error": "description is required"}),
                status_code=400,
                mimetype="application/json"
            )
        
        # Construct the data payload with title and description
        data = {
            "title": title,
            "description": description
        }
        
        # Make HTTP POST request to the target web app
        logger.info(f"Making POST request to: {target_url}")
        logger.info(f"Request data: {json.dumps(data)}")
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        response = requests.post(
            target_url,
            json=data,
            timeout=30,
            headers=headers
        )
        
        response.raise_for_status()
        
        logger.info(f"Response status code: {response.status_code}")
        logger.info(f"Response headers: {dict(response.headers)}")
        logger.info(f"Response body: {response.text}")
        
        # Return the response from the target web app
        return func.HttpResponse(
            json.dumps({
                "status": "success",
                "requested_url": target_url,
                "request_data": data,
                "target_status_code": response.status_code,
                "target_response": response.json() if response.headers.get("content-type") == "application/json" else response.text
            }),
            status_code=200,
            mimetype="application/json"
        )
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Request failed: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": f"Failed to reach target URL: {str(e)}"}),
            status_code=502,
            mimetype="application/json"
        )
    except json.JSONDecodeError:
        logger.error("Invalid JSON in request body")
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON in request body"}),
            status_code=400,
            mimetype="application/json"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": f"An unexpected error occurred: {str(e)}"}),
            status_code=500,
            mimetype="application/json"
        )


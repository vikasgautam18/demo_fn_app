#!/usr/bin/env python3
"""
Local test script for the Azure Function App
Tests the HTTP POST trigger functionality
"""

import sys
import json
import requests
from function_app import http_post_trigger

# Mock Azure Functions HttpRequest class
class MockHttpRequest:
    def __init__(self, body):
        self.body = body
    
    def get_json(self):
        return json.loads(self.body)


class MockHttpResponse:
    def __init__(self, status_code=200, body="", mimetype="text/plain"):
        self.status_code = status_code
        self.body = body
        self.mimetype = mimetype


def test_http_post_trigger():
    """Test the HTTP POST trigger function"""
    
    print("=" * 60)
    print("Testing HTTP POST Trigger Function")
    print("=" * 60)
    
    # Test Case 1: Valid request
    print("\n[Test 1] Valid POST request with title and description")
    request_body = json.dumps({
        "target_url": "https://httpbin.org/post",
        "title": "Test Issue",
        "description": "This is a test issue"
    })
    
    try:
        req = MockHttpRequest(request_body)
        response = http_post_trigger(req)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body:\n{response.get_body().decode()}")
        
        if response.status_code == 200:
            print("✓ Test 1 PASSED\n")
        else:
            print("✗ Test 1 FAILED\n")
    except Exception as e:
        print(f"✗ Test 1 FAILED with error: {str(e)}\n")
    
    # Test Case 2: Missing target_url
    print("[Test 2] Missing target_url")
    request_body = json.dumps({
        "title": "Test Issue",
        "description": "Missing URL"
    })
    
    try:
        req = MockHttpRequest(request_body)
        response = http_post_trigger(req)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body:\n{response.get_body().decode()}")
        
        if response.status_code == 400:
            print("✓ Test 2 PASSED (correctly returned 400)\n")
        else:
            print("✗ Test 2 FAILED\n")
    except Exception as e:
        print(f"✗ Test 2 FAILED with error: {str(e)}\n")
    
    # Test Case 3: Missing title
    print("[Test 3] Missing title")
    request_body = json.dumps({
        "target_url": "https://httpbin.org/post",
        "description": "Missing title"
    })
    
    try:
        req = MockHttpRequest(request_body)
        response = http_post_trigger(req)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body:\n{response.get_body().decode()}")
        
        if response.status_code == 400:
            print("✓ Test 3 PASSED (correctly returned 400)\n")
        else:
            print("✗ Test 3 FAILED\n")
    except Exception as e:
        print(f"✗ Test 3 FAILED with error: {str(e)}\n")
    
    # Test Case 4: Missing description
    print("[Test 4] Missing description")
    request_body = json.dumps({
        "target_url": "https://httpbin.org/post",
        "title": "Test Issue"
    })
    
    try:
        req = MockHttpRequest(request_body)
        response = http_post_trigger(req)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body:\n{response.get_body().decode()}")
        
        if response.status_code == 400:
            print("✓ Test 4 PASSED (correctly returned 400)\n")
        else:
            print("✗ Test 4 FAILED\n")
    except Exception as e:
        print(f"✗ Test 4 FAILED with error: {str(e)}\n")
    
    # Test Case 5: Invalid JSON
    print("[Test 5] Invalid JSON in request")
    request_body = "not valid json"
    
    try:
        req = MockHttpRequest(request_body)
        response = http_post_trigger(req)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body:\n{response.get_body().decode()}")
        
        if response.status_code == 400:
            print("✓ Test 5 PASSED (correctly handled invalid JSON)\n")
        else:
            print("✗ Test 5 FAILED\n")
    except Exception as e:
        print(f"✗ Test 5 FAILED with error: {str(e)}\n")
    
    print("=" * 60)
    print("Testing Complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_http_post_trigger()

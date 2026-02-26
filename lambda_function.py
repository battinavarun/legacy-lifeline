"""
lambda_function.py - AWS Lambda Handler for Legacy Lifeline
This allows the backend to run as a serverless function on AWS.

Deploy this to AWS Lambda for cloud-native operation.
"""

import json
import boto3


def lambda_handler(event, context):
    """
    AWS Lambda entry point.
    This function runs in the cloud whenever someone calls the API.
    
    Input event format:
    {
        "code": "your legacy code here",
        "language": "C" | "C++" | "Java"
    }
    """
    try:
        # Parse input
        if isinstance(event.get("body"), str):
            body = json.loads(event["body"])
        else:
            body = event.get("body", event)
        
        legacy_code = body.get("code", "")
        source_language = body.get("language", "C")
        
        if not legacy_code:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "No code provided"})
            }
        
        # Import and run conversion
        from converter import convert_legacy_code
        result = convert_legacy_code(legacy_code, source_language)
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "success": True,
                "python_code": result["python_code"],
                "explanation": result["explanation"],
                "readme": result.get("full_readme", "")
            })
        }
    
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(e)})
        }
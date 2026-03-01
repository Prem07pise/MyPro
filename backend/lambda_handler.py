"""
Lambda handler for FastAPI application using Mangum adapter.

This module wraps the FastAPI application to make it compatible with AWS Lambda
and API Gateway. It handles the translation between API Gateway events and
FastAPI's ASGI interface.
"""

from mangum import Mangum
from app.main import app

# Create Lambda handler using Mangum adapter
# Mangum translates API Gateway events to ASGI format for FastAPI
handler = Mangum(app, lifespan="off")


def lambda_handler(event, context):
    """
    AWS Lambda handler function.
    
    Args:
        event: API Gateway event containing request information
        context: Lambda context object with runtime information
        
    Returns:
        API Gateway response format with statusCode, headers, and body
    """
    return handler(event, context)

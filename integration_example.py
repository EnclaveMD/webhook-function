"""
Example integration code for calling the webhook function from EnclaveMD services.

This shows how to integrate the webhook function with the Redaction Service
or any other service that needs to send event notifications.
"""

import os
import requests
import logging
from typing import Optional, Dict, Any

# Get webhook URL from environment variable
WEBHOOK_FUNCTION_URL = os.getenv("WEBHOOK_FUNCTION_URL")

def notify_webhook(event_type: str, source: str, data: Dict[str, Any], timeout: int = 5) -> bool:
    """
    Send an event notification to the webhook function.
    
    Args:
        event_type: Type of event (e.g., "document.processed", "document.uploaded")
        source: Source service name (e.g., "redaction-service", "document-service")
        data: Event-specific data dictionary
        timeout: Request timeout in seconds
    
    Returns:
        True if webhook was called successfully, False otherwise
    """
    if not WEBHOOK_FUNCTION_URL:
        logging.debug("WEBHOOK_FUNCTION_URL not set, skipping webhook notification")
        return False
    
    try:
        payload = {
            "eventType": event_type,
            "source": source,
            "data": data
        }
        
        response = requests.post(
            WEBHOOK_FUNCTION_URL,
            json=payload,
            timeout=timeout,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        logging.info(f"Webhook notified successfully: {event_type}", 
                    event_type=event_type, source=source)
        return True
        
    except requests.exceptions.Timeout:
        logging.warning(f"Webhook request timed out: {event_type}")
        return False
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to notify webhook: {e}", 
                      event_type=event_type, error=str(e))
        return False
    except Exception as e:
        logging.error(f"Unexpected error notifying webhook: {e}", error=str(e))
        return False


# Example usage in Redaction Service
def example_document_processed_notification(document_id: int, user_id: int, 
                                           filename: str, pii_count: int, 
                                           text_length: int):
    """
    Example: Notify webhook when a document finishes processing.
    
    This would be called after document processing completes in the Redaction Service.
    """
    notify_webhook(
        event_type="document.processed",
        source="redaction-service",
        data={
            "documentId": document_id,
            "userId": user_id,
            "filename": filename,
            "piiCount": pii_count,
            "textLength": text_length,
            "status": "ready"
        }
    )


# Example usage in Document Service
def example_document_uploaded_notification(document_id: int, user_id: int, 
                                         filename: str, file_size: int):
    """
    Example: Notify webhook when a document is uploaded.
    
    This would be called after a document is successfully uploaded.
    """
    notify_webhook(
        event_type="document.uploaded",
        source="document-service",
        data={
            "documentId": document_id,
            "userId": user_id,
            "filename": filename,
            "fileSize": file_size,
            "status": "uploading"
        }
    )


# Example usage in Agent Service
def example_query_processed_notification(user_id: int, query: str, 
                                        document_count: int, response_time_ms: int):
    """
    Example: Notify webhook when an AI query is processed.
    
    This would be called after an AI query completes.
    """
    notify_webhook(
        event_type="query.processed",
        source="agent-service",
        data={
            "userId": user_id,
            "query": query[:100],  # Truncate for privacy
            "documentCount": document_count,
            "responseTimeMs": response_time_ms
        }
    )

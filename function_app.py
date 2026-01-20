import logging
import json
import os
import azure.functions as func
from datetime import datetime
from azure.communication.email import EmailClient
from email_templates import get_welcome_email_subject, get_welcome_email_html, get_welcome_email_plain

app = func.FunctionApp()


def send_welcome_email(email: str, full_name: str = None, user_id: int = None) -> bool:
    """
    Send welcome email to newly created user.
    
    Args:
        email: User's email address
        full_name: User's full name (optional)
        user_id: User's ID (optional)
    
    Returns:
        True if email sent successfully, False otherwise
    """
    try:
        # Get connection string from environment
        connection_string = os.getenv('AZURE_COMMUNICATION_CONNECTION_STRING')
        
        if not connection_string:
            logging.warning('AZURE_COMMUNICATION_CONNECTION_STRING not configured, skipping email')
            return False
        
        # Get sender email from environment (default to the verified domain)
        sender_email = os.getenv('AZURE_COMMUNICATION_SENDER_EMAIL', 'DoNotReply@470df456-f573-4a67-93f2-f75056d228d7.azurecomm.net')
        
        # Initialize email client
        email_client = EmailClient.from_connection_string(connection_string)
        
        # Generate email content
        subject = get_welcome_email_subject(full_name)
        html_content = get_welcome_email_html(email, full_name, user_id)
        plain_content = get_welcome_email_plain(email, full_name, user_id)
        
        # Create email message
        message = {
            "senderAddress": sender_email,
            "recipients": {
                "to": [{"address": email, "displayName": full_name or email.split('@')[0]}]
            },
            "content": {
                "subject": subject,
                "html": html_content,
                "plainText": plain_content
            }
        }
        
        # Send email
        poller = email_client.begin_send(message)
        result = poller.result()
        
        logging.info(f'Welcome email sent successfully to {email}', {
            'email': email,
            'user_id': user_id,
            'message_id': result.get('messageId', 'unknown')
        })
        
        return True
        
    except Exception as e:
        logging.error(f'Failed to send welcome email to {email}: {str(e)}', {
            'email': email,
            'user_id': user_id,
            'error': str(e)
        })
        return False


@app.route(route="webhook", auth_level=func.AuthLevel.FUNCTION)
def webhook_handler(req: func.HttpRequest) -> func.HttpResponse:
    """
    Webhook receiver that logs events and handles account creation emails.
    Can be called when documents are processed, uploaded, or any other system event.
    """
    logging.info('Webhook function processed a request.')
    
    try:
        # Get request body
        req_body = req.get_json()
        
        # Extract event information
        event_type = req_body.get('eventType', 'unknown')
        timestamp = datetime.utcnow().isoformat()
        event_data = req_body.get('data', {})
        source = req_body.get('source', 'unknown')
        
        # Log the event
        log_data = {
            'timestamp': timestamp,
            'eventType': event_type,
            'data': event_data,
            'source': source
        }
        
        logging.info(f'Event received: {json.dumps(log_data)}')
        
        # Handle account creation event
        if event_type == 'account.created':
            email = event_data.get('email')
            if email:
                full_name = event_data.get('fullName')
                user_id = event_data.get('userId')
                
                # Send welcome email (non-blocking, errors are logged but don't fail the webhook)
                email_sent = send_welcome_email(email, full_name, user_id)
                
                if email_sent:
                    logging.info(f'Account creation email sent for user: {email}')
                else:
                    logging.warning(f'Account creation email failed for user: {email}, but webhook succeeded')
            else:
                logging.warning('account.created event received but email not provided in data')
        
        # You could extend this to:
        # - Store events in Azure Table Storage
        # - Send notifications via Azure Service Bus
        # - Trigger other workflows
        # - Send alerts to monitoring systems
        
        return func.HttpResponse(
            json.dumps({
                'status': 'success',
                'message': f'Event {event_type} logged successfully',
                'timestamp': timestamp
            }),
            status_code=200,
            mimetype='application/json'
        )
        
    except ValueError:
        # Invalid JSON
        logging.error('Invalid JSON in request body')
        return func.HttpResponse(
            json.dumps({'status': 'error', 'message': 'Invalid JSON'}),
            status_code=400,
            mimetype='application/json'
        )
    except Exception as e:
        logging.error(f'Error processing webhook: {str(e)}')
        return func.HttpResponse(
            json.dumps({'status': 'error', 'message': str(e)}),
            status_code=500,
            mimetype='application/json'
        )

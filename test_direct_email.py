import os
from azure.communication.email import EmailClient
from dotenv import load_dotenv


def send_test_email():
    # OPTION 1: use environment variable (recommended)
    connection_string = os.getenv("AZURE_COMMUNICATION_CONNECTION_STRING")

    # OPTION 2: temporarily hardcode for testing (NOT for committed code)
    # connection_string = "endpoint=...;accesskey=..."

    if not connection_string:
        raise RuntimeError("AZURE_COMMUNICATION_CONNECTION_STRING is not set")

    client = EmailClient.from_connection_string(connection_string)

    # CHANGE THIS to your real email
    to_email = os.getenv("DESTINATION_EMAIL")
    if not to_email:
        raise RuntimeError("DESTINATION_EMAIL is not set")

    message = {
        "senderAddress": os.getenv(
            "AZURE_COMMUNICATION_SENDER_EMAIL",
            "DoNotReply@470df456-f573-4a67-93f2-f75056d228d7.azurecomm.net",  # replace if needed
        ),
        "recipients": {
            "to": [{"address": to_email}]
        },
        "content": {
            "subject": "Direct ACS test email",
            "plainText": "Hello from local test_direct_email.py",
            "html": """
            <html>
              <body>
                <h1>Hello from local test_direct_email.py</h1>
              </body>
            </html>
            """,
        },
    }

    print("Sending email to:", to_email)
    poller = client.begin_send(message)
    result = poller.result()
    print("Message sent. Message ID:", result.get("messageId", "unknown"))

if __name__ == "__main__":
    
    load_dotenv()
    
    send_test_email()



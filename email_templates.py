"""
Email templates for EnclaveMD webhook function.
"""

def get_welcome_email_subject(full_name: str = None) -> str:
    """
    Generate welcome email subject line.
    
    Args:
        full_name: User's full name (optional)
    
    Returns:
        Subject line string
    """
    if full_name:
        return f"Welcome to EnclaveMD, {full_name}!"
    return "Welcome to EnclaveMD!"


def get_welcome_email_html(email: str, full_name: str = None, user_id: int = None) -> str:
    """
    Generate HTML welcome email body.
    
    Args:
        email: User's email address
        full_name: User's full name (optional)
        user_id: User's ID (optional)
    
    Returns:
        HTML email body string
    """
    display_name = full_name if full_name else email.split('@')[0]
    
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                background-color: #ffffff;
                border-radius: 8px;
                padding: 30px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .header {{
                text-align: center;
                margin-bottom: 30px;
            }}
            .header h1 {{
                color: #2563eb;
                margin: 0;
                font-size: 28px;
            }}
            .content {{
                margin-bottom: 30px;
            }}
            .content p {{
                margin-bottom: 15px;
            }}
            .button {{
                display: inline-block;
                padding: 12px 24px;
                background-color: #2563eb;
                color: #ffffff;
                text-decoration: none;
                border-radius: 6px;
                font-weight: 600;
                margin: 20px 0;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #e5e5e5;
                font-size: 12px;
                color: #666;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Welcome to EnclaveMD!</h1>
            </div>
            <div class="content">
                <p>Hello {display_name},</p>
                <p>Thank you for creating an account with EnclaveMD. We're excited to have you on board!</p>
                <p>Your account has been successfully created with the email address: <strong>{email}</strong></p>
                <p>You can now start using EnclaveMD to:</p>
                <ul>
                    <li>Upload and manage your medical documents securely</li>
                    <li>Query your documents using AI-powered search</li>
                    <li>Access your information with advanced privacy protection</li>
                </ul>
                <p>If you have any questions or need assistance, please don't hesitate to reach out to our support team.</p>
                <p>Best regards,<br>The EnclaveMD Team</p>
            </div>
            <div class="footer">
                <p>This is an automated message. Please do not reply to this email.</p>
                <p>&copy; 2025 EnclaveMD. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_body


def get_welcome_email_plain(email: str, full_name: str = None, user_id: int = None) -> str:
    """
    Generate plain text welcome email body.
    
    Args:
        email: User's email address
        full_name: User's full name (optional)
        user_id: User's ID (optional)
    
    Returns:
        Plain text email body string
    """
    display_name = full_name if full_name else email.split('@')[0]
    
    plain_body = f"""
Welcome to EnclaveMD!

Hello {display_name},

Thank you for creating an account with EnclaveMD. We're excited to have you on board!

Your account has been successfully created with the email address: {email}

You can now start using EnclaveMD to:
- Upload and manage your medical documents securely
- Query your documents using AI-powered search
- Access your information with advanced privacy protection

If you have any questions or need assistance, please don't hesitate to reach out to our support team.

Best regards,
The EnclaveMD Team

---
This is an automated message. Please do not reply to this email.
© 2025 EnclaveMD. All rights reserved.
    """.strip()
    
    return plain_body

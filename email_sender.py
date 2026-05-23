import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_outreach_email(smtp_server, smtp_port, sender_email, sender_password, 
                        recipient_email, subject, body_content, use_ssl=True):
    """
    Sends an email notification using SMTP.
    Supports standard SSL (typically port 465) and STARTTLS (typically port 587).
    """
    if not recipient_email:
        return False, "Candidate has no email address in the database."
        
    try:
        # Create message container
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        
        # Attach the body text
        msg.attach(MIMEText(body_content, 'plain'))
        
        if use_ssl:
            # SSL Connection (e.g. port 465)
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=10)
        else:
            # STARTTLS Connection (e.g. port 587 or 25)
            server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
            server.starttls()
            
        # Log in and send
        if sender_password:
            server.login(sender_email, sender_password)
            
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()
        return True, "Email sent successfully!"
        
    except Exception as e:
        return False, str(e)

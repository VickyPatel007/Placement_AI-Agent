import io
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import time
from pypdf import PdfReader

def extract_text_from_pdf(pdf_file) -> str:
    """
    Extracts text from a given uploaded PDF file.
    
    Args:
        pdf_file: An UploadedFile object from Streamlit (or a BytesIO object).
        
    Returns:
        str: The extracted text from all pages.
    """
    try:
        if pdf_file is None:
            return ""
            
        pdf_reader = PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        # Simplistic error handling depending on the execution logger in Streamlit later
        print(f"Error extracting text from PDF: {e}")
        return ""

def send_email(sender_email: str, sender_password: str, recipient_email: str, subject: str, body: str, attachment_file=None, attachment_name: str = "resume.pdf") -> tuple[bool, str]:
    """
    Sends an email using Gmail's SMTP server with rate limiting and error handling.
    
    Args:
        sender_email: Gmail address of the sender.
        sender_password: App password for the Gmail address.
        recipient_email: Destination email address.
        subject: Email subject.
        body: The plain text email body (cover letter).
        attachment_file: The Streamlit UploadedFile object to attach.
        attachment_name: Name of the attachment file.
        
    Returns:
        tuple[bool, str]: Success boolean and a status message.
    """
    try:
        # Create message container
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        # Attach body
        msg.attach(MIMEText(body, 'plain'))

        # Attach file if provided
        if attachment_file is not None:
            # We need to reset the file pointer to the beginning to read it again
            attachment_file.seek(0)
            file_data = attachment_file.read()
            
            part = MIMEApplication(file_data, Name=attachment_name)
            part['Content-Disposition'] = f'attachment; filename="{attachment_name}"'
            msg.attach(part)

        # Setup SMTP session
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        
        # Login
        try:
            server.login(sender_email, sender_password)
        except smtplib.SMTPAuthenticationError:
            return False, "SMTP Authentication Failed: Please check your email and App Password."
            
        # Send
        server.send_message(msg)
        server.quit()
        
        # Rate Limiting 20s as required by rules
        time.sleep(20)
        
        return True, f"Email successfully sent to {recipient_email}."
        
    except Exception as e:
        return False, f"Error sending email: {str(e)}"

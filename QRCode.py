import io
import pyqrcode
from base64 import b64encode
import eel

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

#eel inti (detecting web folder)
eel.init('web')


@eel.expose
def dummy(dummy_param):
    print("I got a parameter: ", dummy_param)
    return "string_value", 1, 1.2, True, [1, 2, 3, 4], {"name": "eel"}

#Generating Data when button get clicked and printing on console
@eel.expose
def send_email(recipient_email):

    # Create a secure connection with SMTP server (replace with your SMTP server details)
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:

        # Example usage (replace placeholders with your details)
        sender_email = "qqwjq9916@gmail.com"
        sender_password = "jlxyptsadthuzjyx"  # **Important:** Use an app password, not your main email password
        subject = "Test Email from Python"
        message = "This is a test email sent using Python's smtplib library."
        server.login(sender_email, sender_password)
        # Create a MIMEMultipart message for better formatting (optional, but recommended)
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        # Set message content as plain text
        msg.attach(MIMEText(message, 'plain'))  # You can also use 'html' for HTML content

        # Send the email
        server.sendmail(sender_email, recipient_email, msg.as_string())
        print('Email sent successfully to receivers!')

# custom options
my_options = {
    'mode': "chrome-app",
    'host': 'localhost',
    'port': 8080
}

# eel starting html page with this size
eel.start('index.html', size=(1000, 600))

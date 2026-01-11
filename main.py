import cv2
import threading
import playsound
import smtplib
from configparser import ConfigParser
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import os

# Load configuration
config = ConfigParser()
config.read('config.in')

# Read latitude and longitude from config
Latitude = float(config.get('Location', 'Latitude'))
Longitude = float(config.get('Location', 'Longitude'))

# Email settings
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USERNAME = "saimanoj9850@gmail.com"  # Replace with your email
SMTP_PASSWORD = "rpouzbpqfzsbihpq"                     # WARNING: Do NOT hardcode passwords in production!
RECIPIENT_EMAIL = "uiux695@gmail.com"
# Load the fire detection model
fire_cascade = cv2.CascadeClassifier('fire_detection.xml')

# Initialize webcam
vid = cv2.VideoCapture(0)

# Flag to send email only once per fire event
runOnce = False

# Function to play alarm sound
def play_alarm_sound_function():
    playsound.playsound('fire_Alarm.mp3', True)
    print("Fire alarm end")

# Function to send email with location
def send_mail_function(lat, lon):
    try:
        print("Sending email...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)

        google_maps_link = f"https://www.google.com/maps?q={lat},{lon}"
        message = f"⚠️ Warning: A Fire Accident has been reported!\nLocation: {google_maps_link}"

        msg = MIMEMultipart()
        msg.attach(MIMEText(message, 'plain'))
        msg['Subject'] = "🔥 Fire Alert"
        msg['From'] = SMTP_USERNAME
        msg['To'] = RECIPIENT_EMAIL

        server.sendmail(SMTP_USERNAME, RECIPIENT_EMAIL, msg.as_string())
        server.quit()
        print("Email sent successfully!")
    except Exception as e:
        print(f"Exception in send_mail_function: {e}")

# Main loop for video processing
while True:
    ret, frame = vid.read()
    if not ret:
        print("Failed to read from camera.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect fire
    fire = fire_cascade.detectMultiScale(frame, scaleFactor=1.2, minNeighbors=5)

    if len(fire) > 0:
        print("🔥 Fire detected!")
        for (x, y, w, h) in fire:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)

        # Trigger alarm and email
        if not runOnce:
            print("Initiating alarm and sending email...")
            threading.Thread(target=play_alarm_sound_function).start()
            threading.Thread(target=send_mail_function, args=(Latitude, Longitude)).start()
            runOnce = True
        else:
            print("Alarm and email already triggered.")
    else:
        runOnce = False  # Reset for future detections

    # Show the frame
    cv2.imshow('Fire Detection', frame)

    # Break on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
vid.release()
cv2.destroyAllWindows()

from flask import Flask, request, Response
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import os
from datetime import datetime
import json
import schedule
import time
import threading
import pytz

app = Flask(__name__)

# Twilio credentials
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
YOUR_PHONE_NUMBER = os.environ.get('YOUR_PHONE_NUMBER')

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Timezone
ET = pytz.timezone('America/New_York')

# File to store diary entries
DIARY_FILE = 'meal_diary.json'

# User conversation state
user_state = {
    'current_meal': None,  # 'lunch', 'dinner', 'evening', or None
    'question_step': None,  # 'what', 'portion', 'feeling', or None
    'temp_data': {},  # Temporary storage for current meal being logged
    'last_message_time': None,
    'waiting_for_response': False
}

# Rotating reminder messages
REMINDER_MESSAGES = [
    "🧠 Reminder: Eating healthy keeps your mind sharp and focused. You've got goals to crush today!",
    "💪 Reminder: You set a goal for yourself. This is your chance to prove you can do it. Stay strong!",
    "❤️ Reminder: Taking care of your health makes you the best version of yourself. Your future partner will notice!"
]
reminder_index = 0

def load_diary():
    """Load the meal diary from file"""
    try:
        with open(DIARY_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_diary_entry(meal_type, what_ate, portion, feeling, timestamp):
    """Save a meal entry to the diary"""
    diary = load_diary()
    entry = {
        'timestamp': timestamp,
        'meal_type': meal_type,
        'what_ate': what_ate,
        'portion': portion,
        'feeling': feeling
    }
    diary.append(entry)
    with open(DIARY_FILE, 'w') as f:
        json.dump(diary, f, indent=2)

def save_anytime_entry(food_text, timestamp):
    """Save an anytime food log"""
    diary = load_diary()
    entry = {
        'timestamp': timestamp,
        'meal_type': 'anytime',
        'what_ate': food_text,
        'portion': 'N/A',
        'feeling': 'N/A'
    }
    diary.append(entry)
    with open(DIARY_FILE, 'w') as f:
        json.dump(diary, f, indent=2)

def send_sms(message):
    """Send an SMS message"""
    try:
        msg = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=YOUR_PHONE_NUMBER
        )
        print(f"Message sent: {msg.sid}")
        return True
    except Exception as e:
        print(f"Error sending message: {e}")
        return False

def get_next_reminder():
    """Get next reminder message and rotate"""
    global reminder_index
    message = REMINDER_MESSAGES[reminder_index]
    reminder_index = (reminder_index + 1) % len(REMINDER_MESSAGES)
    return message

def send_reminder_1130():
    """11:30 AM - Lunch prep reminder"""
    send_sms(get_next_reminder())

def send_lunch_checkin():
    """12:30 PM - Ask about lunch"""
    user_state['current_meal'] = 'lunch'
    user_state['question_step'] = 'what'
    user_state['temp_data'] = {}
    user_state['waiting_for_response'] = True
    user_state['last_message_time'] = datetime.now(ET)
    send_sms("What did you eat for lunch?")
    
    # Schedule 10-minute reminder
    threading.Timer(600, check_and_send_reminder, args=['lunch', 'what']).start()

def send_reminder_5pm():
    """5:00 PM - Dinner prep reminder"""
    send_sms(get_next_reminder())

def send_dinner_checkin():
    """6:30 PM - Ask about dinner"""
    user_state['current_meal'] = 'dinner'
    user_state['question_step'] = 'what'
    user_state['temp_data'] = {}
    user_state['waiting_for_response'] = True
    user_state['last_message_time'] = datetime.now(ET)
    send_sms("What did you eat for dinner?")
    
    # Schedule 10-minute reminder
    threading.Timer(600, check_and_send_reminder, args=['dinner', 'what']).start()

def send_reminder_8pm():
    """8:00 PM - Evening snack reminder"""
    send_sms(get_next_reminder())

def send_evening_checkin():
    """9:00 PM - Ask about evening meal"""
    user_state['current_meal'] = 'evening'
    user_state['question_step'] = 'what'
    user_state['temp_data'] = {}
    user_state['waiting_for_response'] = True
    user_state['last_message_time'] = datetime.now(ET)
    send_sms("What did you eat this evening?")
    
    # Schedule 10-minute reminder
    threading.Timer(600, check_and_send_reminder, args=['evening', 'what']).start()

def send_daily_recap():
    """10:00 PM - Daily recap"""
    diary = load_diary()
    now = datetime.now(ET)
    today = now.strftime('%Y-%m-%d')
    
    # Get today's entries
    today_entries = [e for e in diary if e['timestamp'].startswith(today)]
    
    if not today_entries:
        message = "No meals logged today. Tomorrow is a new day - let's make it count! 💪"
        send_sms(message)
        return
    
    # Build the list
    recap = "📊 Today's Food Diary:\n\n"
    for entry in today_entries:
        time_str = entry['timestamp'].split()[1][:5]  # HH:MM
        meal_type = entry['meal_type'].title()
        what = entry['what_ate']
        portion = entry['portion']
        feeling = entry['feeling']
        
        recap += f"⏰ {time_str} - {meal_type}\n"
        recap += f"   Food: {what}\n"
        if portion != 'N/A':
            recap += f"   Portion: {portion}\n"
        if feeling != 'N/A':
            recap += f"   Feeling: {feeling}\n"
        recap += "\n"
    
    # Add encouragement tied to goals
    encouragements = [
        "🧠 Great tracking today! Staying mindful of your nutrition is keeping your mind sharp.",
        "💪 You showed up for yourself today. That's how you prove you can achieve your goals!",
        "❤️ Taking care of yourself like this - that's attractive. Keep building the best version of you!"
    ]
    
    import random
    encouragement = random.choice(encouragements)
    recap += encouragement
    
    send_sms(recap)

def check_and_send_reminder(meal_type, question_step):
    """Check if user still hasn't responded and send reminder"""
    # Only send if they're still waiting on this exact question
    if (user_state['current_meal'] == meal_type and 
        user_state['question_step'] == question_step and
        user_state['waiting_for_response']):
        
        if question_step == 'what':
            send_sms(f"Hey! Still waiting to hear what you ate for {meal_type}. 😊")
        elif question_step == 'portion':
            send_sms("Quick reminder: What was the portion size?")
        elif question_step == 'feeling':
            send_sms("Last question: How did you feel after eating?")
        
        user_state['last_message_time'] = datetime.now(ET)

@app.route('/sms', methods=['POST'])
def receive_sms():
    """Handle incoming SMS messages"""
    incoming_msg = request.form.get('Body', '').strip()
    from_number = request.form.get('From', '')
    
    resp = MessagingResponse()
    
    # Only respond to messages from your number
    if from_number != YOUR_PHONE_NUMBER:
        return str(resp)
    
    timestamp = datetime.now(ET).strftime('%Y-%m-%d %H:%M:%S')
    
    # If we're in a structured check-in flow
    if user_state['current_meal'] and user_state['question_step']:
        user_state['waiting_for_response'] = False
        
        if user_state['question_step'] == 'what':
            # Store what they ate and ask about portion
            user_state['temp_data']['what_ate'] = incoming_msg
            user_state['question_step'] = 'portion'
            user_state['waiting_for_response'] = True
            user_state['last_message_time'] = datetime.now(ET)
            resp.message("What was the portion size?")
            
            # Schedule 10-minute reminder for portion question
            meal = user_state['current_meal']
            threading.Timer(600, check_and_send_reminder, args=[meal, 'portion']).start()
            
        elif user_state['question_step'] == 'portion':
            # Store portion and ask about feeling
            user_state['temp_data']['portion'] = incoming_msg
            user_state['question_step'] = 'feeling'
            user_state['waiting_for_response'] = True
            user_state['last_message_time'] = datetime.now(ET)
            resp.message("How did you feel after?")
            
            # Schedule 10-minute reminder for feeling question
            meal = user_state['current_meal']
            threading.Timer(600, check_and_send_reminder, args=[meal, 'feeling']).start()
            
        elif user_state['question_step'] == 'feeling':
            # Store feeling and save everything
            user_state['temp_data']['feeling'] = incoming_msg
            
            # Save to diary
            save_diary_entry(
                meal_type=user_state['current_meal'],
                what_ate=user_state['temp_data']['what_ate'],
                portion=user_state['temp_data']['portion'],
                feeling=user_state['temp_data']['feeling'],
                timestamp=timestamp
            )
            
            # Reset state
            user_state['current_meal'] = None
            user_state['question_step'] = None
            user_state['temp_data'] = {}
            user_state['waiting_for_response'] = False
            
            resp.message("Thanks!")
    
    else:
        # Anytime logging - just save and thank
        save_anytime_entry(incoming_msg, timestamp)
        resp.message("Thanks!")
    
    return str(resp)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for Render"""
    return "OK", 200

@app.route('/')
def home():
    """Home route"""
    return "Weight Loss Coach is running! 🏃‍♂️", 200

def run_schedule():
    """Run the schedule in a background thread"""
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == '__main__':
    # Schedule daily check-ins (Eastern Time)
    schedule.every().day.at("11:30").do(send_reminder_1130)   # 11:30 AM
    schedule.every().day.at("12:30").do(send_lunch_checkin)   # 12:30 PM
    schedule.every().day.at("17:00").do(send_reminder_5pm)    # 5:00 PM
    schedule.every().day.at("18:30").do(send_dinner_checkin)  # 6:30 PM
    schedule.every().day.at("20:00").do(send_reminder_8pm)    # 8:00 PM
    schedule.every().day.at("21:00").do(send_evening_checkin) # 9:00 PM
    schedule.every().day.at("22:00").do(send_daily_recap)     # 10:00 PM
    
    # Start the scheduler in a background thread
    scheduler_thread = threading.Thread(target=run_schedule, daemon=True)
    scheduler_thread.start()
    
    # Send a welcome message when starting
    send_sms("👋 Your weight loss coach is now active! I'll check in with you throughout the day. Let's do this! 💪")
    
    # Run the Flask app
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

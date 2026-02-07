# DEPLOYMENT GUIDE - Weight Loss Coach

Follow these steps carefully to get your weight loss coach up and running!

---

## Step 1: Create GitHub Repository

1. Go to https://github.com and sign in (create a free account if needed)
2. Click the **"+"** button in the top right corner
3. Select **"New repository"**
4. Repository name: `weight-loss-coach`
5. Keep it **Public**
6. **DO NOT** check "Add a README file"
7. Click **"Create repository"**

✅ Leave this page open - you'll need it in the next step

---

## Step 2: Upload Your Code Files

You should have downloaded 4 files:
- `app.py`
- `requirements.txt`
- `README.md`
- `DEPLOYMENT_GUIDE.md` (this file)

On your GitHub repository page:

1. Click **"uploading an existing file"** (it's a link in the middle of the page)
2. **Drag and drop** all 4 files into the upload area
   OR click **"choose your files"** and select them
3. Scroll down and click **"Commit changes"**

✅ You should now see your 4 files listed in your repository

---

## Step 3: Deploy to Render

1. Go to https://dashboard.render.com
2. Sign in (you already created your account)
3. Click the **"New +"** button in the top right
4. Select **"Web Service"**
5. Click **"Build and deploy from a Git repository"**
6. Click **"Next"**

### Connect Your GitHub

7. Click **"Connect account"** next to GitHub
8. Click **"Authorize Render"**
9. Select **"All repositories"** or just your `weight-loss-coach` repo
10. Click **"Install"**

### Select Your Repository

11. Find **"weight-loss-coach"** in the list
12. Click **"Connect"**

---

## Step 4: Configure Your Web Service

Fill in these settings:

### Basic Settings
- **Name:** `weight-loss-coach` (or anything you want)
- **Region:** Choose **Oregon (US West)** or any region
- **Branch:** `main` (should be auto-selected)
- **Root Directory:** (leave blank)
- **Runtime:** **Python 3**
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`

### Instance Type
- Select **Free** (should be pre-selected)

### Environment Variables

Scroll down to **"Environment Variables"** section.

Click **"Add Environment Variable"** and add these **4 variables** one by one:

#### Variable 1:
- **Key:** `TWILIO_ACCOUNT_SID`
- **Value:** `AC4de7cece055c821baec896623424367a`

#### Variable 2:
- **Key:** `TWILIO_AUTH_TOKEN`
- **Value:** `149b19a426248bcbf849517298fd2141`

#### Variable 3:
- **Key:** `TWILIO_PHONE_NUMBER`
- **Value:** `+18555257975`

#### Variable 4:
- **Key:** `YOUR_PHONE_NUMBER`
- **Value:** `+16503160475`

### Deploy!

13. Scroll to the bottom and click **"Create Web Service"**

---

## Step 5: Wait for Deployment

You'll see a log stream showing the build process. Wait for:
- ✅ "Build successful"
- ✅ "Your service is live"

This takes **2-5 minutes**.

Once live, you'll see a URL at the top like:
```
https://weight-loss-coach-xxxx.onrender.com
```

**Copy this URL!** You'll need it for the next step.

---

## Step 6: Configure Twilio Webhook

Now we need to tell Twilio where to send incoming text messages.

1. Go to https://console.twilio.com/
2. In the left sidebar, click **"Phone Numbers"** → **"Manage"** → **"Active numbers"**
3. Click on your Twilio number: **+18555257975**
4. Scroll down to **"Messaging Configuration"** section
5. Under **"A MESSAGE COMES IN"**:
   - **Webhook:** Paste your Render URL + `/sms`
     - Example: `https://weight-loss-coach-xxxx.onrender.com/sms`
   - **HTTP Method:** Select **POST**
6. Click **"Save configuration"** at the bottom

---

## Step 7: Test It!

You should receive a **welcome text** immediately saying:
> "👋 Your weight loss coach is now active! I'll check in with you throughout the day. Let's do this! 💪"

If you don't receive it, try:
1. Send a test text to **+18555257975** (your Twilio number)
2. You should get back: "Thanks!"

---

## Your Daily Schedule (Eastern Time)

Your coach will text you at:

- **11:30 AM** - Motivational reminder
- **12:30 PM** - "What did you eat for lunch?"
- **5:00 PM** - Motivational reminder
- **6:30 PM** - "What did you eat for dinner?"
- **8:00 PM** - Motivational reminder
- **9:00 PM** - "What did you eat this evening?"
- **10:00 PM** - Daily recap of everything you logged

### How Check-ins Work:
1. You get asked "What did you eat for [meal]?"
2. You reply with what you ate
3. You get asked "What was the portion size?"
4. You reply with portion
5. You get asked "How did you feel after?"
6. You reply with feeling
7. You get "Thanks!" and it's saved

### Anytime Logging:
Text your Twilio number anytime with food you ate, and you'll get "Thanks!" back.

### Reminders:
If you don't respond within 10 minutes, you'll get a gentle reminder.

---

## Troubleshooting

### Not receiving texts?

1. **Check Render is running:**
   - Go to your Render dashboard
   - Your service should show **"Live"** in green
   - If it says "Failed", click on it and check the logs

2. **Check Twilio webhook:**
   - Go to Twilio Console → Active Numbers → Click your number
   - Verify the webhook URL ends with `/sms`
   - Verify it's set to POST

3. **Check environment variables:**
   - In Render, click your service
   - Click "Environment" in the left sidebar
   - Verify all 4 variables are set correctly

4. **Check Render logs:**
   - In Render dashboard, click your service
   - Click "Logs" in the left sidebar
   - Look for any error messages

### Texts coming at wrong times?

The schedule is set to **Eastern Time**. If you're in a different timezone and want to adjust:
1. Go to your GitHub repository
2. Click `app.py`
3. Click the pencil icon (Edit)
4. Find the schedule times near the bottom (lines starting with `schedule.every().day.at`)
5. Change the times (use 24-hour format: 17:00 = 5 PM)
6. Click "Commit changes"
7. Render will automatically redeploy with new times

---

## IMPORTANT SECURITY STEP

Your Twilio Auth Token was shared in our chat conversation. After everything is working, you should regenerate it:

1. Go to https://console.twilio.com/
2. Click the eyeball icon next to "Auth Token"
3. Click "Create new Auth Token"
4. Copy the new token
5. Go to Render → Your service → Environment
6. Click on `TWILIO_AUTH_TOKEN`
7. Update the value with your new token
8. Click "Save Changes"
9. Render will automatically restart with the new token

---

## Need Help?

If something isn't working:
1. Check the Troubleshooting section above
2. Check Render logs for error messages
3. Verify all settings match this guide exactly
4. Make sure your Twilio trial account has credit remaining

---

## You're All Set! 🎉

Your weight loss coach is now running 24/7 in the cloud. It will text you at the scheduled times every day. Stay consistent and crush your goals! 💪

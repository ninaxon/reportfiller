# 🎨 Render.com Deployment Guide (100% FREE)

**Deploy your Telegram bot to Render.com in 10 minutes - completely free!**

---

## ✨ Why Render.com?

- ✅ **FREE Forever** - No credit card required
- ✅ **Easy Setup** - Similar to Railway
- ✅ **Auto-deploys** from GitHub
- ✅ **Built-in SSL** and environment variables
- ✅ **750 hours/month free** (enough for 24/7)

---

## 📋 Prerequisites

- ✅ GitHub account
- ✅ Code pushed to GitHub (already done!)
- ✅ Telegram Bot Token
- ✅ Google Service Account JSON
- ✅ Google Spreadsheet ID

---

## 🚀 Step-by-Step Deployment

### Step 1: Push to GitHub (If Not Done)

```bash
# If you haven't pushed to GitHub yet:
cd /Users/niginajuraeva/Documents/reportfiller

# Create repo on github.com first, then:
git remote add origin https://github.com/YOUR_USERNAME/reportfiller.git
git push -u origin main
```

### Step 2: Sign Up on Render

1. Go to **https://render.com**
2. Click **"Get Started"** or **"Sign Up"**
3. Sign up with **GitHub** (easiest option)
4. Authorize Render to access your GitHub

### Step 3: Create a New Web Service

1. From Render Dashboard, click **"New +"**
2. Select **"Web Service"**
3. Click **"Build and deploy from a Git repository"**
4. Click **"Connect a repository"** (or use existing GitHub connection)

### Step 4: Select Your Repository

1. Find **`reportfiller`** in the list
2. Click **"Connect"**

### Step 5: Configure Service Settings

Fill in the following:

**Basic Settings:**
- **Name:** `reportfiller-bot` (or any name you like)
- **Region:** Choose closest to you (e.g., Oregon USA)
- **Branch:** `main`
- **Root Directory:** (leave empty)

**Build & Deploy:**
- **Runtime:** `Python 3`
- **Build Command:**
  ```
  pip install -r requirements.txt
  ```
- **Start Command:**
  ```
  python3 bot.py
  ```

**Instance Type:**
- Select **"Free"** (must scroll down to see it)

### Step 6: Add Environment Variables

Click on **"Advanced"** or scroll down to **"Environment Variables"**

Add ALL of these variables (click "+ Add Environment Variable" for each):

```bash
# Required Variables:

TELEGRAM_BOT_TOKEN
# Value: your_telegram_bot_token_from_botfather

GOOGLE_SHEETS_SPREADSHEET_ID
# Value: your_spreadsheet_id_from_url

GOOGLE_SERVICE_ACCOUNT_JSON
# Value: paste entire JSON (see formatting below)

SHEET_NAME_ACCESSORIAL
# Value: ACCESSORIAL

SHEET_NAME_REJECTION
# Value: REJECTION

SHEET_NAME_NOT_OUR_TRAILERS
# Value: NOT OUR TRAILERS

SHEET_NAME_DUPLICATES
# Value: duplicates

LOCAL_TIMEZONE
# Value: America/Chicago

ADMIN_TELEGRAM_IDS
# Value: your_telegram_user_id

LOG_LEVEL
# Value: INFO

HEALTH_CHECK_ENABLED
# Value: true

HEALTH_CHECK_PORT
# Value: 8080
```

#### ⚠️ IMPORTANT: Formatting GOOGLE_SERVICE_ACCOUNT_JSON

Your service account JSON must be on **ONE LINE** with no line breaks:

**Method 1: Manual Format**
1. Open `credentials/service-account.json`
2. Copy entire content
3. Remove all line breaks (make it one line)
4. Paste into Render

**Method 2: Use Command Line**
```bash
cat credentials/service-account.json | tr -d '\n'
```
Copy the output and paste into Render.

**Example:**
```
{"type":"service_account","project_id":"your-project","private_key_id":"abc123",...}
```

### Step 7: Deploy!

1. Click **"Create Web Service"** at the bottom
2. Render will start building your service
3. Watch the **Deploy Logs** in real-time

**Build Process:**
```
Building...
Installing dependencies from requirements.txt
Build successful!
Starting service...
Your service is live!
```

This takes about 2-3 minutes.

### Step 8: Verify Deployment

#### Check Health Endpoint:

1. Render gives you a URL like: `https://reportfiller-bot.onrender.com`
2. Visit: `https://reportfiller-bot.onrender.com/health`
3. You should see:
   ```json
   {
     "status": "healthy",
     "bot": "running",
     "sheets": "connected"
   }
   ```

#### Test Bot in Telegram:

1. Open your bot in Telegram
2. Send: `/start`
3. Send: `/help`
4. Try submitting a test case!

---

## ⚙️ Configuration Tips

### Auto-Deploy from GitHub

Render automatically re-deploys when you push to GitHub:

```bash
# Make changes
git add .
git commit -m "Update bot"
git push origin main
```

Render will detect the push and redeploy automatically!

### View Logs

1. Go to Render Dashboard
2. Click on your service
3. Click **"Logs"** tab
4. See real-time logs

### Manual Redeploy

If needed:
1. Go to your service
2. Click **"Manual Deploy"** → **"Deploy latest commit"**

---

## 🔧 Troubleshooting

### Service Won't Start

**Check Build Logs:**
- Dashboard → Your Service → Logs tab
- Look for errors during build

**Common Issues:**

1. **Missing requirements.txt:**
   - Make sure `requirements.txt` is in root directory
   - Check it's committed to GitHub

2. **Wrong Python version:**
   - Render uses Python 3.10+ by default
   - Your code should work fine

3. **Environment variables missing:**
   - Go to Environment tab
   - Verify all variables are set
   - Check `GOOGLE_SERVICE_ACCOUNT_JSON` is valid JSON

### Bot Not Responding

1. **Check Health Endpoint:**
   ```
   https://your-app.onrender.com/health
   ```
   If this fails, bot isn't running.

2. **Check Logs:**
   - Look for connection errors
   - Verify Telegram token is correct
   - Check Google Sheets connection

3. **Verify Sheet Permissions:**
   - Open Google Sheet
   - Share with service account email
   - Email is in JSON: `"client_email"`

### Service Sleeping

**Render free tier sleeps after 15 minutes of inactivity.**

**But your bot should stay awake because:**
- Telegram continuously polls for updates
- Health check endpoint is active
- Bot is always listening

**If it does sleep:**
- It wakes up in ~30 seconds when a message arrives
- This is usually fine for Telegram bots

**To prevent sleeping (optional):**
- Use a free uptime monitor like https://uptimerobot.com
- Ping your health endpoint every 10 minutes

---

## 📊 Monitoring

### Check Service Status

Dashboard shows:
- ✅ Running / 🔴 Failed
- CPU and Memory usage
- Request count
- Response times

### Health Monitoring

Set up external monitoring (free):

**UptimeRobot (recommended):**
1. Go to https://uptimerobot.com
2. Add new monitor
3. URL: `https://your-app.onrender.com/health`
4. Interval: 5 minutes
5. Get email alerts if bot goes down

---

## 💰 Free Tier Limits

**What's Included:**
- 750 hours/month (more than 24/7)
- 100GB bandwidth/month
- Custom domains (optional)
- Automatic SSL
- Build minutes: unlimited

**Limitations:**
- Services sleep after 15 min inactivity
- Cold start ~30 seconds
- Shared CPU (but plenty for your bot)

**Your bot usage:**
- ~720 hours/month (24/7)
- ~1-5GB bandwidth/month
- **Well within free tier! ✅**

---

## 🔄 Updating Environment Variables

1. Go to Dashboard → Your Service
2. Click **"Environment"** tab
3. Edit or add variables
4. Click **"Save Changes"**
5. Service will automatically redeploy

---

## 🎯 Post-Deployment Checklist

- [ ] Health endpoint returns "healthy"
- [ ] Bot responds to `/start`
- [ ] Bot responds to `/help`
- [ ] Test case submission works
- [ ] Data appears in Google Sheets
- [ ] Set up UptimeRobot monitoring (optional)
- [ ] Bookmark Render dashboard URL

---

## 📱 Getting Telegram User ID

Need your user ID for `ADMIN_TELEGRAM_IDS`?

1. Start chat with **@userinfobot** on Telegram
2. It will reply with your user ID
3. Use that number in environment variable

---

## 🆘 Need Help?

**Check These First:**
1. Render deployment logs
2. Health endpoint status
3. Environment variables are correct
4. Google Sheet permissions

**Resources:**
- Render Docs: https://render.com/docs
- Render Community: https://community.render.com
- This project's README.md

---

## ✅ Success Indicators

Your deployment is successful when:

1. ✅ Build completes without errors
2. ✅ Service shows "Live" (green)
3. ✅ Health endpoint returns healthy
4. ✅ Bot responds to commands
5. ✅ Data writes to Google Sheets

---

## 🎉 Congratulations!

Your Telegram bot is now running 24/7 on Render for **FREE**!

**What's Next?**
- Monitor it with UptimeRobot
- Share bot with users
- Check Google Sheets for submissions

**Your bot URL:** `https://your-service-name.onrender.com`

---

**Questions?** Check the logs first, then review this guide!

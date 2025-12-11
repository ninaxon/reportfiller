# ⚡ Railway Quick Start Guide

**Deploy your bot to Railway in 10 minutes!**

## 🎯 Before You Start

Have these ready:
1. ✅ Telegram Bot Token (from @BotFather)
2. ✅ Google Spreadsheet ID (from sheet URL)
3. ✅ Service Account JSON file (`credentials/service-account.json`)
4. ✅ Railway account (free tier is fine)

## 🚀 Quick Deploy Steps

### 1️⃣ Push to GitHub (2 minutes)

```bash
# Create a new repository on GitHub.com first (name it: reportfiller)
# Then run these commands:

cd /Users/niginajuraeva/Documents/reportfiller

# Add GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/reportfiller.git

# Push code
git branch -M main
git push -u origin main
```

### 2️⃣ Deploy on Railway (3 minutes)

1. Go to https://railway.app
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose **reportfiller** repository
5. Railway will start building automatically

### 3️⃣ Set Environment Variables (5 minutes)

In Railway dashboard, go to **Variables** tab and add:

#### Copy-Paste These Variables:

```bash
# 1. Telegram Bot Token (from @BotFather)
TELEGRAM_BOT_TOKEN=paste_your_token_here

# 2. Google Spreadsheet ID (from sheet URL)
GOOGLE_SHEETS_SPREADSHEET_ID=paste_spreadsheet_id_here

# 3. Service Account JSON (IMPORTANT: see below)
GOOGLE_SERVICE_ACCOUNT_JSON=paste_json_here

# 4. Sheet Names (exact names from your Google Sheet)
SHEET_NAME_ACCESSORIAL=ACCESSORIAL
SHEET_NAME_REJECTION=REJECTION
SHEET_NAME_NOT_OUR_TRAILERS=NOT OUR TRAILERS
SHEET_NAME_DUPLICATES=duplicates

# 5. Timezone
LOCAL_TIMEZONE=America/Chicago

# 6. Your Telegram User ID (for admin commands)
ADMIN_TELEGRAM_IDS=your_telegram_user_id

# 7. Optional settings
LOG_LEVEL=INFO
HEALTH_CHECK_ENABLED=true
HEALTH_CHECK_PORT=8080
```

#### ⚠️ Important: GOOGLE_SERVICE_ACCOUNT_JSON Format

1. Open `credentials/service-account.json`
2. Copy the **ENTIRE** content
3. Paste it as **ONE LINE** (no line breaks)

Example:
```
{"type":"service_account","project_id":"your-project","private_key_id":"abc123",...}
```

**Tip:** Use an online JSON formatter to minify it first if needed.

### 4️⃣ Verify Deployment (1 minute)

1. **Check Build Logs:**
   - Railway Dashboard → Deployments → Latest → View Logs
   - Wait for "Application started" message

2. **Test Health Endpoint:**
   - Click on your app URL (Railway provides one)
   - Add `/health` to the URL
   - Should see: `{"status": "healthy"}`

3. **Test Bot in Telegram:**
   - Open your bot in Telegram
   - Send: `/start`
   - Send: `/help`
   - Should get responses!

## ✅ You're Done!

Your bot is now running 24/7 on Railway!

## 🔧 Quick Troubleshooting

### Bot not responding?

**Check 1:** Railway Logs
```
Dashboard → Deployments → Latest → Deploy Logs
```
Look for errors.

**Check 2:** Environment Variables
- Go to Variables tab
- Make sure `GOOGLE_SERVICE_ACCOUNT_JSON` is valid JSON
- Make sure `TELEGRAM_BOT_TOKEN` is correct

**Check 3:** Google Sheet Permissions
- Open your Google Sheet
- Click "Share"
- Add the service account email (from JSON: `"client_email"`)
- Give it "Editor" permissions

### How to get your Telegram User ID?

1. Start a chat with @userinfobot
2. It will reply with your user ID
3. Use that number for `ADMIN_TELEGRAM_IDS`

### How to update the bot?

```bash
# Make changes locally
git add .
git commit -m "Update bot"
git push origin main
```

Railway will auto-deploy!

## 📊 Monitor Your Bot

**Health Check:**
```
https://your-app.railway.app/health
```

**Railway Logs:**
```
Dashboard → Deployments → Latest → Logs
```

**Usage/Costs:**
```
Dashboard → Usage
```
(Free tier: $5/month credit - this bot uses ~$1-2/month)

## 🎉 Success Checklist

- [ ] Code pushed to GitHub
- [ ] Railway project created
- [ ] All environment variables set
- [ ] Health check returns "healthy"
- [ ] Bot responds to `/start` in Telegram
- [ ] Test case submission works

---

**Need detailed help?** See [RAILWAY_DEPLOYMENT.md](RAILWAY_DEPLOYMENT.md)

**Have issues?** Check Railway deployment logs first!

# 🚂 Railway Deployment Guide

This guide will walk you through deploying your Telegram bot to Railway.

## 📋 Prerequisites

Before deploying, make sure you have:
- ✅ A Railway account (sign up at https://railway.app)
- ✅ Your Google Service Account JSON credentials
- ✅ Your Telegram Bot Token
- ✅ Your Google Spreadsheet ID
- ✅ Git installed on your computer

## 🚀 Step-by-Step Deployment

### Step 1: Initialize Git Repository (if not already done)

```bash
cd /Users/niginajuraeva/Documents/reportfiller

# Initialize git (if not already initialized)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit for Railway deployment"
```

### Step 2: Create a Railway Project

1. Go to https://railway.app
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"** or **"Empty Project"**

#### Option A: Deploy from GitHub (Recommended)

1. Push your code to GitHub:
   ```bash
   # Create a new repository on GitHub first, then:
   git remote add origin https://github.com/YOUR_USERNAME/reportfiller.git
   git branch -M main
   git push -u origin main
   ```

2. In Railway, connect your GitHub repository
3. Select the `reportfiller` repository
4. Railway will automatically detect the project

#### Option B: Deploy with Railway CLI

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   # or
   brew install railway
   ```

2. Login to Railway:
   ```bash
   railway login
   ```

3. Initialize and deploy:
   ```bash
   railway init
   railway up
   ```

### Step 3: Configure Environment Variables

In your Railway project dashboard:

1. Click on your project
2. Go to **"Variables"** tab
3. Add the following environment variables:

#### Required Variables:

```bash
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Google Sheets Configuration
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id_here

# Google Service Account Credentials (see instructions below)
GOOGLE_SERVICE_ACCOUNT_JSON=paste_entire_json_here

# Sheet Names
SHEET_NAME_ACCESSORIAL=ACCESSORIAL
SHEET_NAME_REJECTION=REJECTION
SHEET_NAME_NOT_OUR_TRAILERS=NOT OUR TRAILERS
SHEET_NAME_DUPLICATES=duplicates

# Timezone
LOCAL_TIMEZONE=America/Chicago

# Admin Users (comma-separated Telegram user IDs)
ADMIN_TELEGRAM_IDS=your_telegram_id_here

# Optional: Logging
LOG_LEVEL=INFO

# Optional: Health Check
HEALTH_CHECK_ENABLED=true
HEALTH_CHECK_PORT=8080

# Optional: Limits
MAX_CASES_PER_MESSAGE=200
```

#### 📝 How to Set GOOGLE_SERVICE_ACCOUNT_JSON:

1. Open your `credentials/service-account.json` file
2. Copy the **entire JSON content** (including the curly braces)
3. Paste it as a **single line** in Railway

Example format:
```
{"type":"service_account","project_id":"your-project",...}
```

**Important:** Make sure it's properly JSON formatted with no line breaks.

### Step 4: Deploy

Railway will automatically deploy your bot after you've set the environment variables.

**Monitor the deployment:**
1. Go to the **"Deployments"** tab
2. Click on the latest deployment
3. Check the **"Build Logs"** and **"Deploy Logs"**

### Step 5: Verify Bot is Running

1. **Check Health Endpoint** (if enabled):
   - Railway will provide a public URL
   - Visit: `https://your-app.railway.app/health`
   - You should see: `{"status": "healthy", "bot": "running", ...}`

2. **Test in Telegram**:
   - Open your bot in Telegram
   - Send `/start`
   - Send `/help`
   - Try submitting a test case

## 🔧 Troubleshooting

### Bot Not Responding

1. **Check Logs:**
   ```
   Railway Dashboard → Your Project → Deployments → Latest → Deploy Logs
   ```

2. **Common Issues:**
   - ❌ **GOOGLE_SERVICE_ACCOUNT_JSON** not set correctly
     - Make sure it's valid JSON on a single line
     - Verify no extra spaces or quotes

   - ❌ **TELEGRAM_BOT_TOKEN** incorrect
     - Get a new token from @BotFather if needed

   - ❌ **Spreadsheet permissions**
     - Share your Google Sheet with the service account email
     - Email is in your service account JSON: `"client_email"`

### Check Environment Variables

In Railway dashboard:
1. Go to **Variables** tab
2. Verify all required variables are set
3. Click **"Redeploy"** if you made changes

### View Real-time Logs

```bash
# If using Railway CLI
railway logs
```

Or in the Railway dashboard:
- Go to your project
- Click **"Deployments"**
- Click latest deployment
- View **"Deploy Logs"**

## 🔄 Updating Your Bot

### From GitHub (if connected):

```bash
# Make your changes locally
git add .
git commit -m "Update bot configuration"
git push origin main
```

Railway will automatically redeploy.

### Using Railway CLI:

```bash
# Make your changes locally
railway up
```

### Manual Redeploy:

In Railway dashboard:
1. Go to your project
2. Click **"Deployments"**
3. Click **"Redeploy"**

## 📊 Monitoring

### Health Check Endpoint

If `HEALTH_CHECK_ENABLED=true`, visit:
```
https://your-app.railway.app/health
```

Response:
```json
{
  "status": "healthy",
  "bot": "running",
  "sheets": "connected",
  "timestamp": "2025-12-10T12:00:00Z"
}
```

### View Metrics

Railway Dashboard → Your Project → **Metrics** tab shows:
- CPU usage
- Memory usage
- Network traffic

## 💰 Cost Management

**Railway Free Tier:**
- $5 worth of usage per month (free)
- This bot should stay well within free tier limits

**To monitor usage:**
1. Railway Dashboard → **Usage** tab
2. Check current month's consumption

## 🔐 Security Best Practices

1. ✅ **Never commit** `.env` file or credentials to Git
2. ✅ Use Railway's environment variables
3. ✅ Restrict Google Sheet access to service account only
4. ✅ Set `ADMIN_TELEGRAM_IDS` to limit admin commands
5. ✅ Regularly rotate your Telegram Bot Token

## 📞 Support

If you encounter issues:
1. Check the Railway deployment logs
2. Verify all environment variables
3. Test Google Sheets access separately
4. Contact Railway support: https://railway.app/help

## ✅ Deployment Checklist

- [ ] Git repository initialized
- [ ] Pushed to GitHub (or using Railway CLI)
- [ ] Railway project created
- [ ] All environment variables configured
- [ ] Service account JSON added correctly
- [ ] Google Sheet shared with service account
- [ ] Bot deployed successfully
- [ ] Health check endpoint responding
- [ ] Bot responds to `/start` in Telegram
- [ ] Test case submission works

---

**Congratulations! Your bot is now running on Railway! 🎉**

# Setup Instructions for Your Bot

## ✅ What's Already Done

- ✅ Bot token configured: `8233...R4k`
- ✅ Spreadsheet ID configured: `1vRg-Ro...ENug`
- ✅ Service account credentials file in place
- ✅ .env file created with all settings

## 🔧 What You Need to Do Now

### Step 1: Share Your Google Spreadsheet (REQUIRED)

1. Open your Google Spreadsheet:
   - URL: https://docs.google.com/spreadsheets/d/1vRg-RoITIETXroF9aZU5uNzLWoS8UTKrmw5Yi7-ENug/edit

2. Click the **"Share"** button (top right)

3. In the "Add people and groups" field, paste this email:
   ```
   qc-bot-access@feisty-album-465905-r4.iam.gserviceaccount.com
   ```

4. Select **"Editor"** permissions from the dropdown

5. Click **"Send"** or **"Done"**

### Step 2: Get Your Telegram User ID (For Admin Commands)

1. Open Telegram and search for: **@userinfobot**

2. Send any message to the bot

3. It will reply with your user ID (example: `123456789`)

4. Add your user ID to the `.env` file:
   - Open: `/Users/niginajuraeva/Documents/reportfiller/.env`
   - Find the line: `TELEGRAM_ADMIN_IDS=`
   - Add your ID: `TELEGRAM_ADMIN_IDS=YOUR_USER_ID_HERE`
   - Save the file

### Step 3: Verify Google Sheets API is Enabled

1. Go to: https://console.cloud.google.com/apis/dashboard

2. Select your project: **feisty-album-465905-r4**

3. Check if "Google Sheets API" is in the list of enabled APIs

4. If not, click **"+ ENABLE APIS AND SERVICES"**
   - Search for "Google Sheets API"
   - Click it and click **"ENABLE"**

### Step 4: Test the Connection

After completing steps 1-3, run:

```bash
cd /Users/niginajuraeva/Documents/reportfiller
./scripts/migrate_schema.sh
```

You should see:
```
✓ Connected to spreadsheet: [Your Spreadsheet Name]
✓ Schema verification complete
```

### Step 5: Start the Bot

#### Option A: Run Locally (for testing)

```bash
cd /Users/niginajuraeva/Documents/reportfiller
python3 bot.py
```

#### Option B: Run with Docker

```bash
cd /Users/niginajuraeva/Documents/reportfiller
docker-compose up -d
docker-compose logs -f
```

### Step 6: Test in Telegram

1. Open Telegram

2. Search for your bot (you can find the bot username in @BotFather)

3. Start a conversation or add the bot to a group

4. Send: `/start`
   - You should get a welcome message

5. Send: `/help`
   - You should see detailed help

6. Try submitting a test case:
   ```
   /accessorial
   Load number: TEST-001
   DRIVER: Test Driver
   ACTION: Test Action
   ```

7. Check your Google Spreadsheet - you should see a new row in the `accessorial` sheet!

## 🐛 Troubleshooting

### Bot doesn't respond?

1. Check the bot is running:
   ```bash
   ps aux | grep bot.py
   ```

2. Check logs for errors:
   ```bash
   # If running locally
   tail -f bot.log

   # If running with Docker
   docker-compose logs -f
   ```

### "Permission denied" error?

- Make sure you shared the spreadsheet with the service account email (Step 1)
- Make sure you gave "Editor" permissions (not just "Viewer")

### "Spreadsheet not found" error?

- Double-check the spreadsheet ID in `.env` matches your spreadsheet URL
- Make sure the spreadsheet exists and you have access to it

### API not enabled error?

- Complete Step 3 to enable Google Sheets API

## 📞 Quick Reference

**Your Configuration:**
- Bot Token: `8233273398:AAHt8P76XJsUKiOLXFixXv8CYg-UaGeCR4k`
- Spreadsheet ID: `1vRg-RoITIETXroF9aZU5uNzLWoS8UTKrmw5Yi7-ENug`
- Service Account: `qc-bot-access@feisty-album-465905-r4.iam.gserviceaccount.com`

**Spreadsheet URL:**
https://docs.google.com/spreadsheets/d/1vRg-RoITIETXroF9aZU5uNzLWoS8UTKrmw5Yi7-ENug/edit

**Files Location:**
- Config: `/Users/niginajuraeva/Documents/reportfiller/.env`
- Credentials: `/Users/niginajuraeva/Documents/reportfiller/credentials/service-account.json`

**Useful Commands:**
```bash
# Test connection
./scripts/migrate_schema.sh

# Run locally
python3 bot.py

# Run with Docker
docker-compose up -d

# View logs
docker-compose logs -f

# Stop bot
docker-compose down
```

## ✅ Checklist

- [ ] Spreadsheet shared with service account email (Editor permissions)
- [ ] Your Telegram user ID added to `.env` file
- [ ] Google Sheets API enabled in Google Cloud Console
- [ ] Connection test successful (`./scripts/migrate_schema.sh`)
- [ ] Bot running (local or Docker)
- [ ] Bot responds to `/start` in Telegram
- [ ] Test case submission works

Once all boxes are checked, your bot is fully operational! 🎉

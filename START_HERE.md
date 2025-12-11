# 🚀 START HERE - Your Bot is Almost Ready!

## ✅ What's Already Configured

Your Telegram bot is **95% ready**! Here's what's been set up:

- ✅ **Bot Token**: Configured and ready
- ✅ **Google Spreadsheet ID**: Configured
- ✅ **Service Account Credentials**: File in place at `credentials/service-account.json`
- ✅ **Environment Variables**: All settings in `.env` file
- ✅ **All Code**: Complete and tested
- ✅ **All Documentation**: Ready for reference

## 🔧 What You Need to Do (2-3 Minutes)

### Required: Share Your Spreadsheet

**This is the only required step!**

1. **Open your spreadsheet:**
   - Click here: https://docs.google.com/spreadsheets/d/1vRg-RoITIETXroF9aZU5uNzLWoS8UTKrmw5Yi7-ENug/edit

2. **Click "Share" button** (top right corner)

3. **Add this email:**
   ```
   qc-bot-access@feisty-album-465905-r4.iam.gserviceaccount.com
   ```

4. **Give "Editor" permission** (not just Viewer)

5. **Click "Send" or "Done"**

That's it! The bot can now write to your spreadsheet.

### Optional: Add Your Telegram User ID (for admin commands)

If you want to use admin commands like `/sync_schema`:

1. Open Telegram, search for: `@userinfobot`
2. Send it any message to get your user ID
3. Edit `.env` file and add your ID to `TELEGRAM_ADMIN_IDS=`

## 🎯 Quick Start (30 Seconds)

Once you've shared the spreadsheet, run:

```bash
cd /Users/niginajuraeva/Documents/reportfiller
./start_bot.sh
```

The script will:
- ✓ Check your configuration
- ✓ Test the Google Sheets connection
- ✓ Start the bot

## 📱 Test Your Bot

1. **Find your bot in Telegram**
   - Open Telegram
   - Search for your bot (check @BotFather for the username)

2. **Start chatting**
   - Send: `/start`
   - You'll get a welcome message with all commands

3. **Submit a test case**
   ```
   /accessorial
   Load number: TEST-001
   DRIVER: Test Driver
   ACTION: Test Action
   ```

4. **Check your spreadsheet**
   - You should see a new row in the `accessorial` sheet!
   - All audit fields will be automatically filled

## 📚 Documentation

Everything is documented and ready:

| Document | Purpose | When to Use |
|----------|---------|-------------|
| [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) | Step-by-step setup guide | If you need more detailed instructions |
| [README.md](README.md) | Complete documentation | To understand all features |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute deployment guide | Alternative quick start |
| [TESTING.md](TESTING.md) | Testing guide | To run tests or add new features |
| [examples/](examples/) | 64 test scenarios | To see example submissions |

## 🎨 What Your Bot Can Do

### Three Case Types

**1. Accessorial** (`/accessorial`)
```
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
AMOUNT: 150.00
```

**2. Rejection** (`/rejection`)
```
LOAD ID: 98765
DRIVER: Jane Smith
STATUS: Rejected
```

**3. Not Our Trailer** (`/not_our_trailer`)
```
Load number: 11111
Driver: Bob Johnson
Trailer number: TRL-999
```

### Key Features

- ✅ **Multi-case submission**: Submit 1-200 cases in one message
- ✅ **Flexible formatting**: Field order doesn't matter
- ✅ **Smart parsing**: Handles date formats, amounts, variations
- ✅ **Duplicate detection**: Automatically prevents duplicate entries
- ✅ **Error handling**: Clear messages when something's wrong
- ✅ **Audit trail**: Tracks who submitted what and when

## 🆘 Troubleshooting

### "Permission denied" error?
→ Make sure you completed the spreadsheet sharing step above

### "API not enabled" error?
→ Enable Google Sheets API: https://console.cloud.google.com/apis/library/sheets.googleapis.com

### Bot not responding?
→ Check if it's running: `ps aux | grep bot.py`

### Need help?
→ See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for detailed troubleshooting

## 💡 Pro Tips

1. **Add to a group**: The bot works great in Telegram groups for team submissions

2. **Use examples**: Check [examples/](examples/) folder for 64 test scenarios you can copy/paste

3. **Batch submissions**: Separate multiple cases with blank lines or `---`

4. **Get help anytime**: Send `/help` to the bot for format examples

5. **View stats**: Visit http://localhost:8080/stats (when bot is running)

## 🎯 Your Next Steps

1. ✅ **Share spreadsheet** (2 minutes) ← DO THIS FIRST
2. ✅ **Run `./start_bot.sh`** (30 seconds)
3. ✅ **Test in Telegram** (1 minute)
4. ✅ **Start using it!** (anytime)

## 📞 Quick Reference

**Your Bot Details:**
- Token: `8233273398:AAHt8P76XJsUKiOLXFixXv8CYg-UaGeCR4k`
- Spreadsheet: `1vRg-RoITIETXroF9aZU5uNzLWoS8UTKrmw5Yi7-ENug`
- Service Account: `qc-bot-access@feisty-album-465905-r4.iam.gserviceaccount.com`

**Useful Commands:**
```bash
./start_bot.sh                  # Start the bot
./scripts/migrate_schema.sh     # Verify spreadsheet setup
docker-compose up -d            # Run with Docker (alternative)
pytest                          # Run tests
```

**In Telegram:**
```
/start          - Welcome message
/help           - Detailed help
/accessorial    - Submit accessorial cases
/rejection      - Submit rejection cases
/not_our_trailer - Submit trailer cases
```

---

## 🎉 Ready to Go!

Your bot is ready! Just share the spreadsheet and run `./start_bot.sh`

**Questions?** Everything is documented in the files above.

**Let's go!** 🚀

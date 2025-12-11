"""
Telegram bot for case submission to Google Sheets.
Handles commands, parsing, and sheet updates.
"""
import logging
import asyncio
from typing import Optional
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

from config import Config
from parser import CaseType, parse_message, ParseError
from sheets_manager import SheetsManager

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, Config.LOG_LEVEL)
)
logger = logging.getLogger(__name__)

# Conversation states
WAITING_FOR_CASES = 1

# Store pending case type for each conversation
pending_submissions = {}


class TelegramBot:
    """Main bot class handling all Telegram interactions."""

    def __init__(self, sheets_manager: SheetsManager):
        self.sheets = sheets_manager
        self.application = None

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        await update.message.reply_text(
            "Welcome to the Case Submission Bot!\n\n"
            "Available commands:\n"
            "/accessorial - Submit accessorial cases\n"
            "/rejection - Submit rejection cases\n"
            "/not_our_trailer - Submit not-our-trailer cases\n"
            "/help - Show detailed help\n"
            "/sync_schema - (Admin only) Verify and update sheet schemas"
        )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command with detailed format examples."""
        help_text = """
📋 **Case Submission Bot - User Guide**

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **HOW TO SUBMIT CASES**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Step 1:** Choose your case type and send the command:
  • /rejection - For rejection cases
  • /accessorial - For accessorial cases
  • /not_our_trailer - For not-our-trailer cases

**Step 2:** Copy the template below and fill in your data

**Step 3:** Send the filled template as a reply

**Step 4:** Bot will confirm submission ✅

💡 **Tips:**
• You can submit multiple cases at once (separate with blank line or ---)
• Field order doesn't matter
• Leave optional fields empty if not needed
• Reply "cancel" anytime to stop

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 **TEMPLATE 1: REJECTION**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Required:** LOAD ID, DRIVER, STATUS

OPS:
DSP:
BROKER:
LOAD ID:
DRIVER:
DRV TYPE:
STATUS:
REASON:
TIMESTAMP:
PU APPT:

**Example:**
```
OPS: West
DSP: FastDSP
BROKER: Prime Logistics
LOAD ID: 12345
DRIVER: John Smith
DRV TYPE: OC
STATUS: Rejected
REASON: Late pickup
TIMESTAMP: 2025-12-10 14:30
PU APPT: 2025-12-10 08:00
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 **TEMPLATE 2: ACCESSORIAL**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Required:** Load number, DRIVER, ACTION

TEAM:
BRANCH:
DSP:
BROKER:
Load number:
DRIVER:
LANE:
XTRA PAY:
ACTION:
AMOUNT:
Started date:
Last updated date:
NOTES:
Closed By:
QC Name:

**Example:**
```
TEAM: QC-West
BRANCH: Dallas
DSP: SuperDSP
BROKER: FastBroker
Load number: 87654
DRIVER: Jane Doe
LANE: TX->NY
XTRA PAY: yes
ACTION: Detention
AMOUNT: 150.00
Started date: 2025-12-09 10:00
Last updated date: 2025-12-10 12:00
NOTES: Waited 3 hours at dock
Closed By: Manager1
QC Name: Sarah
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 **TEMPLATE 3: NOT OUR TRAILER**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Required:** Load number, Driver, Trailer number

Team:
Branch OPS:
DSP:
Load number:
Driver:
Trailer owner:
Trailer number:
Drop Location:
Drop Date:
Status:

**Example:**
```
Team: East
Branch OPS: Atlanta
DSP: QuickDSP
Load number: 55443
Driver: Mike Johnson
Trailer owner: ABC Rentals
Trailer number: TRL-9988
Drop Location: Warehouse A
Drop Date: 2025-12-11
Status: Pending
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❓ **MULTIPLE CASES AT ONCE**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Separate cases with a blank line or "---":

```
LOAD ID: 12345
DRIVER: John
STATUS: Rejected

---

LOAD ID: 12346
DRIVER: Jane
STATUS: Approved
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Need help? Contact your administrator.
"""
        await update.message.reply_text(help_text)

    async def accessorial_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /accessorial command."""
        return await self._start_case_submission(update, context, CaseType.ACCESSORIAL)

    async def rejection_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /rejection command."""
        return await self._start_case_submission(update, context, CaseType.REJECTION)

    async def not_our_trailer_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /not_our_trailer command."""
        return await self._start_case_submission(update, context, CaseType.NOT_OUR_TRAILER)

    async def _start_case_submission(self, update: Update, context: ContextTypes.DEFAULT_TYPE, case_type: str):
        """Start a case submission conversation."""
        user_id = update.effective_user.id
        pending_submissions[user_id] = case_type

        case_type_display = case_type.replace("_", " ").title()

        await update.message.reply_text(
            f"📝 **{case_type_display} Submission**\n\n"
            f"Please paste one or more {case_type_display.upper()} cases.\n"
            f"Separate multiple cases with a blank line or '---'.\n\n"
            f"Reply with 'cancel' to stop.\n\n"
            f"See /help for format examples."
        )

        return WAITING_FOR_CASES

    async def receive_cases(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming case data."""
        user_id = update.effective_user.id
        user_name = update.effective_user.username or update.effective_user.first_name or str(user_id)
        chat_id = update.effective_chat.id
        message_id = update.message.message_id

        # Check if user has a pending submission
        if user_id not in pending_submissions:
            await update.message.reply_text(
                "⚠️ Please start by using one of the submission commands:\n"
                "/accessorial, /rejection, or /not_our_trailer"
            )
            return ConversationHandler.END

        case_type = pending_submissions[user_id]
        text = update.message.text

        # Handle cancel
        if text.lower().strip() == 'cancel':
            del pending_submissions[user_id]
            await update.message.reply_text("❌ Submission cancelled.")
            return ConversationHandler.END

        # Parse the message
        try:
            status_msg = await update.message.reply_text("⏳ Processing cases...")

            successful_cases, failed_cases = parse_message(
                text,
                case_type,
                max_cases=Config.MAX_CASES_PER_MESSAGE
            )

            if not successful_cases and not failed_cases:
                await status_msg.edit_text(
                    "⚠️ No valid case data found. Please check your format and try again.\n"
                    "Use /help to see format examples."
                )
                return WAITING_FOR_CASES

            # Insert successful cases
            inserted_uuids = []
            duplicate_uuids = []

            if successful_cases:
                try:
                    inserted_uuids, duplicate_uuids = self.sheets.insert_cases(
                        successful_cases,
                        case_type,
                        user_id,
                        user_name,
                        chat_id,
                        message_id,
                    )
                except Exception as e:
                    logger.error(f"Failed to insert cases: {e}")
                    await status_msg.edit_text(
                        f"❌ Error writing to Google Sheets: {str(e)}\n"
                        f"Please try again or contact an administrator."
                    )
                    return ConversationHandler.END

            # Build response message
            response = self._build_response_message(
                case_type,
                len(successful_cases),
                len(failed_cases),
                len(inserted_uuids),
                len(duplicate_uuids),
                failed_cases,
            )

            await status_msg.edit_text(response)

            # Clear pending submission
            del pending_submissions[user_id]
            return ConversationHandler.END

        except ParseError as e:
            await update.message.reply_text(
                f"❌ Parse error: {str(e)}\n\n"
                f"Please check your format and try again. Use /help for examples."
            )
            return WAITING_FOR_CASES

        except Exception as e:
            logger.error(f"Unexpected error processing cases: {e}", exc_info=True)
            await update.message.reply_text(
                f"❌ Unexpected error: {str(e)}\n"
                f"Please try again or contact an administrator."
            )
            return ConversationHandler.END

    def _build_response_message(
        self,
        case_type: str,
        total_parsed: int,
        total_failed: int,
        inserted_count: int,
        duplicate_count: int,
        failed_cases: list,
    ) -> str:
        """Build a formatted response message."""
        case_type_display = case_type.replace("_", " ").title()

        lines = [f"✅ {case_type_display} Submission Complete\n"]

        # Summary
        if inserted_count > 0:
            lines.append(f"✓ {inserted_count} case(s) inserted successfully")

        if duplicate_count > 0:
            lines.append(f"⊗ {duplicate_count} duplicate(s) skipped")

        if total_failed > 0:
            lines.append(f"✗ {total_failed} case(s) failed validation")

        # Details about failures
        if failed_cases:
            lines.append("\nFailed Cases:")
            for block_num, error in failed_cases[:5]:  # Show first 5 failures
                lines.append(f"• Block #{block_num}: {error}")

            if len(failed_cases) > 5:
                lines.append(f"• ... and {len(failed_cases) - 5} more")

        # Sheet link
        sheet_url = f"https://docs.google.com/spreadsheets/d/{Config.GOOGLE_SHEETS_SPREADSHEET_ID}"
        lines.append(f"\nView Spreadsheet: {sheet_url}")

        return "\n".join(lines)

    async def sync_schema_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /sync_schema command (admin only)."""
        user_id = update.effective_user.id

        if not Config.is_admin(user_id):
            await update.message.reply_text("❌ This command is restricted to administrators.")
            return

        status_msg = await update.message.reply_text("🔄 Verifying and updating schemas...")

        try:
            from parser import get_column_schema, get_duplicates_schema

            all_changes = []

            # Check each case type sheet
            for case_type in [CaseType.ACCESSORIAL, CaseType.REJECTION, CaseType.NOT_OUR_TRAILER]:
                schema = get_column_schema(case_type)
                success, changes = self.sheets.verify_and_update_schema(case_type, schema)

                if changes:
                    all_changes.append(f"**{case_type}:**")
                    all_changes.extend([f"  • {change}" for change in changes])

            # Check duplicates sheet
            dup_schema = get_duplicates_schema()
            success, changes = self.sheets.verify_and_update_schema(Config.SHEET_NAME_DUPLICATES, dup_schema)

            if changes:
                all_changes.append(f"**{Config.SHEET_NAME_DUPLICATES}:**")
                all_changes.extend([f"  • {change}" for change in changes])

            if all_changes:
                response = "✅ Schema verification complete.\n\n**Changes made:**\n" + "\n".join(all_changes)
            else:
                response = "✅ All schemas are up to date. No changes needed."

            await status_msg.edit_text(response)

        except Exception as e:
            logger.error(f"Schema sync failed: {e}", exc_info=True)
            await status_msg.edit_text(f"❌ Schema sync failed: {str(e)}")

    async def cancel_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /cancel command."""
        user_id = update.effective_user.id
        if user_id in pending_submissions:
            del pending_submissions[user_id]
            await update.message.reply_text("❌ Submission cancelled.")
        else:
            await update.message.reply_text("No active submission to cancel.")

        return ConversationHandler.END

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors."""
        logger.error(f"Update {update} caused error {context.error}", exc_info=context.error)

        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ An unexpected error occurred. Please try again or contact an administrator."
            )

    def setup(self):
        """Set up the bot application."""
        # Create application
        self.application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()

        # Conversation handler for case submissions
        conv_handler = ConversationHandler(
            entry_points=[
                CommandHandler("accessorial", self.accessorial_command),
                CommandHandler("rejection", self.rejection_command),
                CommandHandler("not_our_trailer", self.not_our_trailer_command),
            ],
            states={
                WAITING_FOR_CASES: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.receive_cases)
                ],
            },
            fallbacks=[CommandHandler("cancel", self.cancel_command)],
            per_user=True,
            per_chat=False,
        )

        # Add handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("sync_schema", self.sync_schema_command))
        self.application.add_handler(conv_handler)

        # Error handler
        self.application.add_error_handler(self.error_handler)

        logger.info("Bot handlers configured")

    def run(self):
        """Run the bot."""
        logger.info("Starting bot polling...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Main entry point."""
    # Validate configuration
    errors = Config.validate()
    if errors:
        logger.error("Configuration errors:")
        for error in errors:
            logger.error(f"  - {error}")
        return

    logger.info("Configuration validated successfully")

    # Initialize sheets manager
    try:
        service_account_info = Config.get_service_account_info()
        sheets = SheetsManager(
            Config.GOOGLE_SHEETS_SPREADSHEET_ID,
            service_account_info,
            Config.LOCAL_TIMEZONE,
        )
        sheets.connect()
        logger.info("Connected to Google Sheets")
    except Exception as e:
        logger.error(f"Failed to initialize Google Sheets: {e}")
        return

    # Start health check server if enabled
    if Config.HEALTH_CHECK_ENABLED:
        from health_check import run_flask
        from threading import Thread
        import health_check
        health_check.sheets_manager = sheets

        health_thread = Thread(target=run_flask, daemon=True)
        health_thread.start()
        logger.info(f"Health check server started on port {Config.HEALTH_CHECK_PORT}")

    # Create and run bot
    bot = TelegramBot(sheets)
    bot.setup()
    bot.run()


if __name__ == "__main__":
    main()

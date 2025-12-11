"""
Optional health check HTTP server for monitoring bot status.
"""
import asyncio
from flask import Flask, jsonify
import logging
from threading import Thread

from config import Config

logger = logging.getLogger(__name__)

app = Flask(__name__)
sheets_manager = None


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "telegram-case-bot"
    }), 200


@app.route('/stats', methods=['GET'])
def stats():
    """Statistics endpoint."""
    if sheets_manager is None:
        return jsonify({
            "error": "Sheets manager not initialized"
        }), 503

    try:
        stats_24h = sheets_manager.get_stats(hours=24)
        return jsonify({
            "last_24_hours": stats_24h,
        }), 200
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        return jsonify({
            "error": str(e)
        }), 500


def run_flask():
    """Run Flask app in a separate thread."""
    app.run(host='0.0.0.0', port=Config.HEALTH_CHECK_PORT, debug=False, use_reloader=False)


async def start_health_server(sheets_mgr):
    """Start the health check server."""
    global sheets_manager
    sheets_manager = sheets_mgr

    thread = Thread(target=run_flask, daemon=True)
    thread.start()
    logger.info(f"Health check server started on port {Config.HEALTH_CHECK_PORT}")

import aiosqlite
import time
import os
import logging

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_FILE = os.path.join(DATA_DIR, "stats_history.db")
logger = logging.getLogger(__name__)


async def init_db():
    try:
        async with aiosqlite.connect(DB_FILE) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS stats_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp INTEGER NOT NULL,
                    network_name TEXT,
                    raw_paid INTEGER,
                    raw_unpaid INTEGER
                )
            """)
            await db.commit()
        logger.info(f"[StatsHistory] DB initialized at {DB_FILE}")
    except Exception as e:
        logger.error(f"[StatsHistory] Failed to init DB: {e}")


async def save_record(timestamp, network_name, raw_paid, raw_unpaid):
    try:
        bucket = (timestamp // 900000) * 900000
        async with aiosqlite.connect(DB_FILE) as db:
            async with db.execute("""
                SELECT id FROM stats_history
                WHERE network_name = ? AND timestamp >= ? AND timestamp < ?
            """, (network_name, bucket, bucket + 900000)) as cursor:
                if await cursor.fetchone():
                    logger.info(f"[StatsHistory] Skipping duplicate for {network_name} at {timestamp}")
                    return
            await db.execute("""
                INSERT INTO stats_history (timestamp, network_name, raw_paid, raw_unpaid)
                VALUES (?, ?, ?, ?)
            """, (timestamp, network_name, raw_paid, raw_unpaid))
            await db.commit()
        logger.info(f"[StatsHistory] Saved record for {network_name} at {timestamp}")
    except Exception as e:
        logger.error(f"[StatsHistory] Failed to save record: {e}")


async def get_history(network_name, since=0):
    try:
        async with aiosqlite.connect(DB_FILE) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT timestamp, network_name, raw_paid, raw_unpaid
                FROM stats_history
                WHERE network_name = ? AND timestamp > ?
                ORDER BY timestamp ASC
            """, (network_name, since)) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"[StatsHistory] Failed to get history: {e}")
        return []


async def cleanup_old_records(retention_days=30):
    try:
        cutoff = int((time.time() - (retention_days * 24 * 60 * 60)) * 1000)
        async with aiosqlite.connect(DB_FILE) as db:
            await db.execute("DELETE FROM stats_history WHERE timestamp < ?", (cutoff,))
            await db.commit()
            deleted = db.total_changes
        if deleted > 0:
            logger.info(f"[StatsHistory] Purged {deleted} old records")
    except Exception as e:
        logger.error(f"[StatsHistory] Cleanup failed: {e}")

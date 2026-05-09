import sqlite3
import os
import logging
from datetime import datetime

logger = logging.getLogger('OSINT_Forensics')

class ForensicDatabase:
    def __init__(self):
        self.db_path = os.path.join(os.environ.get('EVIDENCE_DIR', './evidence'), 'forensic_evidence.db')
        self._init_db()

    def _init_db(self):
        """Initialize the forensic database and chain of custody table."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chain_of_custody (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    action TEXT NOT NULL,
                    target_url TEXT NOT NULL,
                    sha256_hash TEXT NOT NULL
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")

    def log_event(self, action, target_url, sha256_hash):
        """Add a new entry to the chain of custody."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + 'Z'
            cursor.execute('''
                INSERT INTO chain_of_custody (timestamp, action, target_url, sha256_hash)
                VALUES (?, ?, ?, ?)
            ''', (timestamp, action, target_url, sha256_hash))
            conn.commit()
            conn.close()
            logger.debug(f"Forensic Event Logged: {action} | {target_url}")
        except Exception as e:
            logger.error(f"Failed to log forensic event: {e}")

    def get_last_events(self, limit=10):
        """Retrieve the latest entries for the PDF report."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT timestamp, action, target_url, sha256_hash FROM chain_of_custody ORDER BY id DESC LIMIT ?', (limit,))
            rows = cursor.fetchall()
            conn.close()
            return rows
        except Exception as e:
            logger.error(f"Failed to fetch last events: {e}")
            return []

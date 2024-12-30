import sqlite3
import time

def execute_with_retry(sql, params=(), attempts=5, delay=1, db_name = 'curify_ideas.db'):
    for attempt in range(attempts):
        try:
            with sqlite3.connect(db_name) as conn:
                cursor = conn.cursor()
                cursor.execute(sql, params)
                conn.commit()
                break
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e) and attempt < attempts - 1:
                time.sleep(delay)
            else:
                raise e

# def enable_wal_mode(db_name = 'curify_ideas.db'):
#     with sqlite3.connect(db_name) as conn:
#         cursor = conn.cursor()
#         cursor.execute("PRAGMA journal_mode=WAL;")
#         conn.commit()

# # Create SQLite DB and table
# def create_db(db_name = 'curify_ideas.db'):
#     with sqlite3.connect(db_name, timeout=30) as conn:
#         c = conn.cursor()
#         c.execute('''CREATE TABLE IF NOT EXISTS sessions (
#             session_id TEXT,
#             ip_address TEXT,
#             project_desc TEXT,
#             idea_desc TEXT,
#             idea_analysis TEXT,
#             prioritization_steps TEXT,
#             timestamp DATETIME,
#             PRIMARY KEY (session_id, timestamp)
#             )
#         ''')
#         conn.commit()

# # Function to insert session data into the SQLite database
# def insert_session_data(session_id, ip_address, project_desc, idea_desc, idea_analysis, prioritization_steps, db_name = 'curify_ideas.db'):
#     execute_with_retry('''
#         INSERT INTO sessions (session_id, ip_address, project_desc, idea_desc, idea_analysis, prioritization_steps, timestamp)
#         VALUES (?, ?, ?, ?, ?, ?, ?)
#     ''', (session_id, ip_address, project_desc, idea_desc, json.dumps(idea_analysis), json.dumps(prioritization_steps), datetime.now()), db_name)
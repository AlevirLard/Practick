import psycopg2
from psycopg2.extras import DictCursor
from config import DB_CONFIG

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=DictCursor)

def init_user(user_id):
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO user_settings (user_id) VALUES (%s) ON CONFLICT DO NOTHING;", (user_id,))
    conn.commit()
    conn.close()

def save_daily_log(user_id, mood, work_hours, sleep_hours, comment):
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO daily_logs (user_id, log_date, mood, work_hours, sleep_hours, comment)
            VALUES (%s, CURRENT_DATE, %s, %s, %s, %s)
            ON CONFLICT (user_id, log_date) 
            DO UPDATE SET mood=EXCLUDED.mood, work_hours=EXCLUDED.work_hours, sleep_hours=EXCLUDED.sleep_hours, comment=EXCLUDED.comment;
        """, (user_id, mood, work_hours, sleep_hours, comment))
    conn.commit()
    conn.close()

def get_avg_stats(user_id, days):
    conn = get_db_connection()
    query = """
        SELECT AVG(mood)::NUMERIC(3,1) as avg_mood, 
               AVG(work_hours)::NUMERIC(3,1) as avg_work, 
               AVG(sleep_hours)::NUMERIC(3,1) as avg_sleep 
        FROM daily_logs 
        WHERE user_id = %s AND log_date >= CURRENT_DATE - INTERVAL '%s day'
    """
    with conn.cursor() as cur:
        cur.execute(query, (user_id, days))
        res = cur.fetchone()
    conn.close()
    return res

def get_history_logs(user_id):
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT log_date, mood, work_hours, sleep_hours FROM daily_logs WHERE user_id = %s ORDER BY log_date DESC LIMIT 7", (user_id,))
        rows = cur.fetchall()
    conn.close()
    return rows

def delete_all_user_data(user_id):
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM daily_logs WHERE user_id = %s", (user_id,))
    conn.commit()
    conn.close()

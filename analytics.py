import io
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from database import get_db_connection

def calculate_insights(user_id):
    conn = get_db_connection()
    query = "SELECT mood, work_hours, sleep_hours FROM daily_logs WHERE user_id = %s"
    df = pd.read_sql_query(query, conn, params=(user_id,))
    conn.close()
    
    if len(df) < 5:
        return "💡 Нужно хотя бы 5 записей, чтобы я смог найти скрытые взаимосвязи."
        
    insights = ["🔍 **Твои инсайты:**\n"]
    corr_sleep_mood = df['sleep_hours'].corr(df['mood'])
    corr_work_mood = df['work_hours'].corr(df['mood'])
    
    if corr_sleep_mood > 0.3:
        insights.append("• 😴 Твое настроение заметно улучшается, когда ты спишь дольше!")
    if corr_work_mood < -0.3:
        insights.append("• 📉 Похоже, долгая учеба/работа выматывает тебя и снижает настроение.")
        
    avg_mood_good_sleep = df[df['sleep_hours'] >= 7]['mood'].mean()
    avg_mood_bad_sleep = df[df['sleep_hours'] < 7]['mood'].mean()
    
    if pd.notna(avg_mood_good_sleep) and pd.notna(avg_mood_bad_sleep):
        insights.append(f"\n• При сне >= 7ч настроение в среднем: {avg_mood_good_sleep:.1f}")
        insights.append(f"• При сне < 7ч настроение в среднем: {avg_mood_bad_sleep:.1f}")
        
    return "\n".join(insights)

def generate_trend_graph(user_id):
    conn = get_db_connection()
    query = "SELECT log_date, mood, work_hours, sleep_hours FROM daily_logs WHERE user_id = %s ORDER BY log_date DESC LIMIT 10"
    df = pd.read_sql_query(query, conn, params=(user_id,))
    conn.close()
    
    if df.empty:
        return None
        
    df = df.sort_values('log_date')
    
    plt.figure(figsize=(10, 5))
    plt.plot(df['log_date'], df['mood'], marker='o', label='Настроение (1-5)', color='orange', linewidth=2)
    plt.bar(df['log_date'], df['work_hours'], alpha=0.4, label='Работа (ч)', color='blue')
    plt.plot(df['log_date'], df['sleep_hours'], marker='s', label='Сон (ч)', color='green', linestyle='--')
    
    plt.title('Тренды за последние 10 дней')
    plt.xlabel('Дата')
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return buf

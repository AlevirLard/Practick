CREATE TABLE user_settings (
    user_id BIGINT PRIMARY KEY,
    reminder_time TIME DEFAULT '21:00:00'
);

CREATE TABLE daily_logs (
    id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES user_settings(user_id) ON DELETE CASCADE,
    log_date DATE DEFAULT CURRENT_DATE,
    mood INT CHECK (mood BETWEEN 1 AND 5),
    work_hours NUMERIC(4,1),
    sleep_hours NUMERIC(4,1),
    comment TEXT,
    CONSTRAINT unique_user_date UNIQUE (user_id, log_date)
);

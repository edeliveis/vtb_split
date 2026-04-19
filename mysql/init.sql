CREATE TABLE IF NOT EXISTS vtb (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(32) NOT NULL UNIQUE,
    status VARCHAR(64) NOT NULL DEFAULT 'no_pai',
    name VARCHAR(255) NOT NULL DEFAULT 'Новый пользователь',
    sms_code VARCHAR(16),
    sms_expires DATETIME
);

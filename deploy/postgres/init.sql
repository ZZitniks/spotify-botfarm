-- Создание таблицы аккаунтов
CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(100),
    password_hash VARCHAR(255) NOT NULL,
    platform VARCHAR(50) DEFAULT 'spotify',
    is_active BOOLEAN DEFAULT TRUE,
    proxy_id INTEGER,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMP,
    success_count INTEGER DEFAULT 0,
    fail_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    track_url TEXT NOT NULL,
    task_type VARCHAR(50) DEFAULT 'listen',
    duration_seconds INTEGER DEFAULT 180,
    accounts_count INTEGER DEFAULT 1,
    status VARCHAR(50) DEFAULT 'pending',
    metadata JSONB,
    results JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT
);

-- Создание таблицы прокси
CREATE TABLE IF NOT EXISTS proxies (
    id SERIAL PRIMARY KEY,
    address VARCHAR(255) NOT NULL UNIQUE,
    protocol VARCHAR(10) DEFAULT 'http',
    country VARCHAR(2),
    is_active BOOLEAN DEFAULT TRUE,
    success_count INTEGER DEFAULT 0,
    fail_count INTEGER DEFAULT 0,
    last_checked TIMESTAMP,
    last_used TIMESTAMP,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создание таблицы результатов
CREATE TABLE IF NOT EXISTS task_results (
    id SERIAL PRIMARY KEY,
    task_id INTEGER REFERENCES tasks(id),
    account_id INTEGER REFERENCES accounts(id),
    worker_id VARCHAR(100),
    success BOOLEAN,
    listened_seconds INTEGER,
    actions JSONB,
    error_message TEXT,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_accounts_active ON accounts(is_active);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_created ON tasks(created_at);
CREATE INDEX idx_proxies_active ON proxies(is_active);
CREATE INDEX idx_results_task ON task_results(task_id);

INSERT INTO accounts (email, username, password_hash, platform) VALUES
('test1@example.com', 'test_user1', 'hashed_password_1', 'spotify'),
('test2@example.com', 'test_user2', 'hashed_password_2', 'spotify')
ON CONFLICT (email) DO NOTHING;

INSERT INTO proxies (address, protocol, country) VALUES
('http://proxy1.example.com:8080', 'http', 'US'),
('http://proxy2.example.com:8080', 'http', 'GB')
ON CONFLICT (address) DO NOTHING;
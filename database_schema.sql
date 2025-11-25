-- 顾问管理系统数据库表结构
-- 创建时间: 2024-01-01
-- 字符集: utf8mb4
-- 排序规则: utf8mb4_unicode_ci

-- 创建数据库
CREATE DATABASE IF NOT EXISTS advisor_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE advisor_db;

-- 用户表
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    email VARCHAR(255) NOT NULL COMMENT '邮箱地址',
    phone VARCHAR(32) NULL COMMENT '手机号码',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希值',
    name VARCHAR(64) NOT NULL COMMENT '用户姓名',
    gender ENUM('male', 'female', 'unspecified') NOT NULL DEFAULT 'unspecified' COMMENT '性别',
    date_of_birth DATE NULL COMMENT '出生日期',
    bio VARCHAR(200) NULL COMMENT '个人简介',
    avatar_url VARCHAR(255) NULL COMMENT '头像URL',
    is_active TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否激活',
    is_advisor TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否为顾问',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    -- 索引
    UNIQUE KEY uk_users_email (email),
    UNIQUE KEY uk_users_phone (phone),
    KEY idx_users_is_active (is_active),
    KEY idx_users_is_advisor (is_advisor)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- 顾问表
CREATE TABLE advisors (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '顾问ID',
    user_id BIGINT NOT NULL COMMENT '关联用户ID',
    display_name VARCHAR(64) NOT NULL COMMENT '显示名称',
    headline VARCHAR(128) NULL COMMENT '头衔',
    about_me TEXT NULL COMMENT '详细介绍',
    work_experience_years INT NOT NULL DEFAULT 0 COMMENT '工作年限',
    readings_count INT NOT NULL DEFAULT 0 COMMENT '咨询次数',
    rating DECIMAL(3,2) NOT NULL DEFAULT 0.00 COMMENT '评分',
    response_time_hours DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT '响应时间(小时)',
    on_time_rate DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT '准时率',
    accuracy_rate DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT '准确率',
    status ENUM('in_service', 'out_of_service') NOT NULL DEFAULT 'out_of_service' COMMENT '服务状态',
    avatar_url VARCHAR(255) NULL COMMENT '头像URL',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    -- 外键约束
    CONSTRAINT fk_advisors_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- 索引
    UNIQUE KEY uk_advisors_user_id (user_id),
    UNIQUE KEY uk_advisors_display_name (display_name),
    KEY idx_advisors_status (status),
    KEY idx_advisors_rating (rating),
    KEY idx_advisors_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='顾问表';

-- 顾问服务表
CREATE TABLE advisor_services (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '服务ID',
    advisor_id BIGINT NOT NULL COMMENT '关联顾问ID',
    service_type ENUM('text', 'audio', 'video', 'chat') NOT NULL COMMENT '服务类型',
    is_enabled TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否启用',
    price_cents INT NOT NULL DEFAULT 0 COMMENT '价格(分)',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    -- 外键约束
    CONSTRAINT fk_advisor_services_advisor_id FOREIGN KEY (advisor_id) REFERENCES advisors(id) ON DELETE CASCADE,
    
    -- 唯一约束和索引
    UNIQUE KEY uq_service_type_advisor (service_type, advisor_id),
    KEY idx_advisor_services_advisor_id (advisor_id),
    KEY idx_advisor_services_service_type (service_type),
    KEY idx_advisor_services_is_enabled (is_enabled)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='顾问服务表';

-- 插入初始数据（可选）
-- 插入一个测试用户
INSERT INTO users (email, password_hash, name, is_active) VALUES 
('test@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', '测试用户', 1);

-- 插入一个测试顾问
INSERT INTO advisors (user_id, display_name, headline, status) VALUES 
(1, '测试顾问', '专业咨询师', 'in_service');

-- 插入顾问服务
INSERT INTO advisor_services (advisor_id, service_type, is_enabled, price_cents) VALUES 
(1, 'text', 1, 5000),
(1, 'audio', 1, 8000),
(1, 'video', 0, 12000);

-- 创建视图（可选）
CREATE VIEW vw_active_advisors AS
SELECT 
    a.id,
    a.user_id,
    a.display_name,
    a.headline,
    a.about_me,
    a.work_experience_years,
    a.readings_count,
    a.rating,
    a.response_time_hours,
    a.on_time_rate,
    a.accuracy_rate,
    a.status,
    a.avatar_url,
    u.name as user_name,
    u.email as user_email
FROM advisors a
INNER JOIN users u ON a.user_id = u.id
WHERE a.status = 'in_service' AND u.is_active = 1;

-- 显示表结构信息
SHOW TABLES;

-- 显示各表的详细信息
SELECT 
    TABLE_NAME,
    TABLE_COMMENT,
    TABLE_ROWS,
    CREATE_TIME,
    UPDATE_TIME
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'advisor_db';

-- 显示表字段信息
SELECT 
    TABLE_NAME,
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT,
    COLUMN_COMMENT
FROM information_schema.COLUMNS 
WHERE TABLE_SCHEMA = 'advisor_db'
ORDER BY TABLE_NAME, ORDINAL_POSITION;
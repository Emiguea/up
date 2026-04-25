CREATE DATABASE IF NOT EXISTS food_recommendation 
DEFAULT CHARACTER SET utf8mb4 
DEFAULT COLLATE utf8mb4_unicode_ci;

USE food_recommendation;

CREATE TABLE IF NOT EXISTS up_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mid BIGINT NOT NULL UNIQUE COMMENT 'UP主UID',
    name VARCHAR(100) NOT NULL COMMENT 'UP主名称',
    avatar VARCHAR(500) COMMENT '头像URL',
    signature TEXT COMMENT '签名',
    follower_count INT DEFAULT 0 COMMENT '粉丝数',
    video_count INT DEFAULT 0 COMMENT '视频数',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_mid (mid),
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='UP主信息表';

CREATE TABLE IF NOT EXISTS videos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bvid VARCHAR(20) NOT NULL UNIQUE COMMENT '视频BV号',
    aid BIGINT UNIQUE COMMENT '视频AV号',
    up_mid BIGINT NOT NULL COMMENT 'UP主UID',
    title VARCHAR(200) NOT NULL COMMENT '视频标题',
    description TEXT COMMENT '视频简介',
    cover VARCHAR(500) COMMENT '封面URL',
    duration INT DEFAULT 0 COMMENT '时长(秒)',
    view_count INT DEFAULT 0 COMMENT '播放量',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    danmaku_count INT DEFAULT 0 COMMENT '弹幕数',
    comment_count INT DEFAULT 0 COMMENT '评论数',
    collect_count INT DEFAULT 0 COMMENT '收藏数',
    share_count INT DEFAULT 0 COMMENT '分享数',
    publish_time DATETIME COMMENT '发布时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_bvid (bvid),
    INDEX idx_up_mid (up_mid),
    INDEX idx_publish_time (publish_time),
    FOREIGN KEY (up_mid) REFERENCES up_users(mid) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='视频信息表';

CREATE TABLE IF NOT EXISTS restaurants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL COMMENT '餐厅名称',
    city VARCHAR(50) COMMENT '城市',
    address VARCHAR(500) COMMENT '详细地址',
    latitude FLOAT COMMENT '纬度',
    longitude FLOAT COMMENT '经度',
    cuisine VARCHAR(100) COMMENT '菜系',
    price_range VARCHAR(50) COMMENT '价格区间',
    avg_price FLOAT COMMENT '人均价格',
    rating FLOAT DEFAULT 0.0 COMMENT '评分',
    total_view_count BIGINT DEFAULT 0 COMMENT '总播放量',
    total_like_count BIGINT DEFAULT 0 COMMENT '总点赞数',
    mention_count INT DEFAULT 0 COMMENT '提及次数',
    hot_score FLOAT DEFAULT 0.0 COMMENT '热度分数',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_city (city),
    INDEX idx_cuisine (cuisine),
    INDEX idx_hot_score (hot_score DESC),
    INDEX idx_avg_price (avg_price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='餐厅信息表';

CREATE TABLE IF NOT EXISTS video_restaurants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL COMMENT '视频ID',
    restaurant_id INT NOT NULL COMMENT '餐厅ID',
    mention_count_in_video INT DEFAULT 0 COMMENT '该视频中提及次数',
    extracted_from VARCHAR(50) COMMENT '提取来源: title/description/danmaku/comment',
    confidence FLOAT DEFAULT 0.0 COMMENT '置信度',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_video_restaurant (video_id, restaurant_id),
    INDEX idx_video_id (video_id),
    INDEX idx_restaurant_id (restaurant_id),
    FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='视频与餐厅关联表';

CREATE TABLE IF NOT EXISTS danmakus (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL COMMENT '视频ID',
    content TEXT NOT NULL COMMENT '弹幕内容',
    send_time FLOAT COMMENT '发送时间点(秒)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='弹幕表';

CREATE TABLE IF NOT EXISTS comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id INT NOT NULL COMMENT '视频ID',
    rpid BIGINT UNIQUE COMMENT '评论ID',
    user_mid BIGINT COMMENT '用户UID',
    user_name VARCHAR(100) COMMENT '用户名',
    content TEXT NOT NULL COMMENT '评论内容',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    reply_count INT DEFAULT 0 COMMENT '回复数',
    publish_time DATETIME COMMENT '发布时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_rpid (rpid),
    FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表';

CREATE TABLE IF NOT EXISTS user_feedbacks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '餐厅ID',
    user_name VARCHAR(100) COMMENT '用户名称',
    rating FLOAT COMMENT '评分(1-5)',
    content TEXT COMMENT '反馈内容',
    check_in_date DATE COMMENT '打卡日期',
    avg_price_actual FLOAT COMMENT '实际人均消费',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_created_at (created_at DESC),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户反馈表';

INSERT INTO restaurants (name, city, address, cuisine, avg_price, price_range, total_view_count, total_like_count, mention_count, hot_score) VALUES
('海底捞火锅', '北京', '北京市朝阳区三里屯', '火锅', 120, '100-200', 5000000, 300000, 150, 0.85),
('海底捞火锅', '上海', '上海市黄浦区南京东路', '火锅', 130, '100-200', 4500000, 280000, 140, 0.82),
('巴奴毛肚火锅', '郑州', '郑州市金水区花园路', '火锅', 110, '100-200', 3000000, 200000, 100, 0.75),
('小龙坎火锅', '成都', '成都市锦江区春熙路', '火锅', 95, '50-100', 4000000, 250000, 120, 0.78),
('海底捞火锅', '广州', '广州市天河区天河路', '火锅', 125, '100-200', 3500000, 220000, 110, 0.76),
('佩姐老火锅', '重庆', '重庆市渝中区解放碑', '火锅', 100, '50-100', 3800000, 240000, 115, 0.77),
('文和友老长沙龙虾馆', '长沙', '长沙市天心区坡子街', '湘菜', 80, '50-100', 2500000, 180000, 90, 0.70),
('点都德', '广州', '广州市越秀区北京路', '粤菜', 90, '50-100', 3200000, 210000, 105, 0.73),
('陶陶居', '广州', '广州市荔湾区上下九', '粤菜', 100, '50-100', 2800000, 190000, 95, 0.71),
('南京大牌档', '南京', '南京市鼓楼区狮子桥', '苏菜', 75, '50-100', 2000000, 150000, 80, 0.65),
('外婆家', '杭州', '杭州市上城区湖滨', '浙菜', 65, '50-100', 1800000, 140000, 75, 0.63),
('西贝莜面村', '北京', '北京市海淀区中关村', '西北菜', 85, '50-100', 1500000, 120000, 70, 0.60),
('太二酸菜鱼', '深圳', '深圳市南山区科技园', '川菜', 95, '50-100', 2200000, 160000, 85, 0.68),
('喜茶', '广州', '广州市天河区天环广场', '甜品', 30, '0-50', 1000000, 80000, 60, 0.55),
('奈雪的茶', '深圳', '深圳市福田区星河COCO Park', '甜品', 35, '0-50', 900000, 75000, 55, 0.52),
('元气寿司', '上海', '上海市浦东新区陆家嘴', '日料', 80, '50-100', 1200000, 95000, 65, 0.58),
('鼎泰丰', '北京', '北京市朝阳区国贸', '台湾菜', 150, '100-200', 1800000, 130000, 72, 0.62),
('小肥羊', '呼和浩特', '呼和浩特市新城区', '火锅', 90, '50-100', 1100000, 85000, 58, 0.56),
('呷哺呷哺', '北京', '北京市西城区西单', '火锅', 70, '50-100', 950000, 78000, 52, 0.53),
('和府捞面', '上海', '上海市静安区南京西路', '快餐', 45, '0-50', 800000, 65000, 48, 0.50);

INSERT INTO up_users (mid, name, avatar, signature, follower_count, video_count) VALUES
(946974, '徐大sao', '', '一个爱吃的小伙', 15000000, 500),
(401742377, '小翔哥', '', '美食博主', 10000000, 400),
(391853962, '密子君', '', '美食探店', 8000000, 350),
(23659569, '大sao', '', '吃播', 5000000, 300),
(390463963, '敬汉卿', '', '美食挑战', 12000000, 600),
(10330740, '刘墉干净又卫生', '', '印度美食', 8000000, 450),
(437352851, '小贝饿了', '', '美食探店', 6000000, 320),
(401319432, '张同学', '', '乡村美食', 18000000, 200),
(254463269, '食贫道', '', '美食纪录片', 5000000, 250),
(546195, '老饭骨', '', '厨艺教学', 7000000, 400);

INSERT INTO videos (bvid, aid, up_mid, title, description, cover, duration, view_count, like_count, danmaku_count, comment_count, collect_count, share_count, publish_time) VALUES
('BV1xx411c7mD', 123456, 946974, '探店北京最火的海底捞火锅！', '今天带大家看看北京最火的海底捞火锅，体验一下他们的服务到底有多好。', '', 600, 5000000, 300000, 10000, 5000, 50000, 10000, '2024-01-15 12:00:00'),
('BV1yy411c7mE', 123457, 401742377, '上海探店：点都德早茶真的好吃吗？', '今天来上海最有名的早茶店点都德，看看他们的早茶到底怎么样。', '', 720, 3200000, 210000, 8000, 4000, 35000, 8000, '2024-01-20 14:00:00'),
('BV1zz411c7mF', 123458, 391853962, '重庆小龙坎火锅，辣到怀疑人生！', '今天带大家体验正宗的重庆小龙坎火锅，看看这个辣度你能接受吗？', '', 540, 4000000, 250000, 12000, 6000, 45000, 9000, '2024-02-01 10:00:00'),
('BV1aa411c7mG', 123459, 390463963, '广州文和友打卡，网红店真的值得去吗？', '今天来打卡广州最火的网红店文和友，看看这个店到底值不值得来。', '', 660, 2500000, 180000, 7000, 3500, 28000, 6500, '2024-02-10 16:00:00'),
('BV1bb411c7mH', 123460, 437352851, '深圳太二酸菜鱼，排队2小时值得吗？', '今天带大家看看深圳排队最火的太二酸菜鱼，看看这个酸菜鱼到底有多好吃。', '', 480, 2200000, 160000, 6500, 3200, 25000, 5800, '2024-02-15 18:00:00');

INSERT INTO video_restaurants (video_id, restaurant_id, mention_count_in_video, extracted_from, confidence) VALUES
(1, 1, 15, 'title,description', 0.95),
(2, 8, 12, 'title,description', 0.92),
(3, 4, 18, 'title,description', 0.93),
(4, 7, 10, 'title,description', 0.90),
(5, 13, 8, 'title,description', 0.91);

INSERT INTO user_feedbacks (restaurant_id, user_name, rating, content, avg_price_actual) VALUES
(1, '美食爱好者', 5, '服务真的超级好，火锅味道也很棒，强烈推荐！', 125),
(1, '吃货小王', 4, '味道不错，就是人太多了，建议早点去排队。', 130),
(8, '早茶达人', 5, '点都德的早茶真的没话说，虾饺皇超好吃！', 95),
(4, '火锅爱好者', 5, '小龙坎的辣真的很正宗，毛肚超脆！', 100),
(7, '湘菜粉丝', 4, '文和友的环境很有特色，小龙虾味道也不错。', 85);

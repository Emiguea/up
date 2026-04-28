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

CREATE TABLE IF NOT EXISTS xiaohongshu_posts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '关联餐厅ID',
    xhs_note_id VARCHAR(100) UNIQUE COMMENT '小红书笔记ID',
    title VARCHAR(200) COMMENT '笔记标题',
    content TEXT COMMENT '笔记内容',
    author_nickname VARCHAR(100) COMMENT '作者昵称',
    author_id VARCHAR(100) COMMENT '作者ID',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    comment_count INT DEFAULT 0 COMMENT '评论数',
    collect_count INT DEFAULT 0 COMMENT '收藏数',
    share_count INT DEFAULT 0 COMMENT '分享数',
    image_urls JSON COMMENT '图片URL列表',
    publish_time DATETIME COMMENT '发布时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_xhs_note_id (xhs_note_id),
    INDEX idx_publish_time (publish_time DESC),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='小红书笔记表';

CREATE TABLE IF NOT EXISTS xiaohongshu_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    post_id INT NOT NULL COMMENT '笔记ID',
    xhs_comment_id VARCHAR(100) UNIQUE COMMENT '小红书评论ID',
    content TEXT COMMENT '评论内容',
    author_nickname VARCHAR(100) COMMENT '评论者昵称',
    author_id VARCHAR(100) COMMENT '评论者ID',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    publish_time DATETIME COMMENT '发布时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_post_id (post_id),
    INDEX idx_xhs_comment_id (xhs_comment_id),
    FOREIGN KEY (post_id) REFERENCES xiaohongshu_posts(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='小红书评论表';

CREATE TABLE IF NOT EXISTS dianping_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '关联餐厅ID',
    dp_review_id VARCHAR(100) UNIQUE COMMENT '大众点评评论ID',
    shop_name VARCHAR(200) COMMENT '店铺名称',
    content TEXT COMMENT '评论内容',
    author_nickname VARCHAR(100) COMMENT '评论者昵称',
    author_id VARCHAR(100) COMMENT '评论者ID',
    rating INT COMMENT '评分(1-5)',
    rating_food FLOAT COMMENT '口味评分',
    rating_environment FLOAT COMMENT '环境评分',
    rating_service FLOAT COMMENT '服务评分',
    avg_price_actual FLOAT COMMENT '实际人均消费',
    image_urls JSON COMMENT '图片URL列表',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    response_count INT DEFAULT 0 COMMENT '回复数',
    publish_time DATETIME COMMENT '发布时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_dp_review_id (dp_review_id),
    INDEX idx_publish_time (publish_time DESC),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='大众点评评论表';

CREATE TABLE IF NOT EXISTS sentiment_analyses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '关联餐厅ID',
    source_platform ENUM('bilibili', 'xiaohongshu', 'dianping') NOT NULL COMMENT '数据来源平台',
    source_id INT COMMENT '来源数据ID',
    source_type ENUM('comment', 'danmaku', 'post', 'review') COMMENT '来源类型',
    content TEXT COMMENT '原始分析内容',
    sentiment_label ENUM('positive', 'negative', 'neutral') NOT NULL COMMENT '情感标签',
    sentiment_score FLOAT NOT NULL COMMENT '情感分数(-1.0 ~ 1.0)',
    confidence FLOAT DEFAULT 0.5 COMMENT '置信度',
    positive_keywords JSON COMMENT '正向关键词',
    negative_keywords JSON COMMENT '负向关键词',
    sentiment_dimensions JSON COMMENT '各维度情感分析结果',
    analysis_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '分析时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_source_platform (source_platform),
    INDEX idx_sentiment_label (sentiment_label),
    INDEX idx_analysis_time (analysis_time DESC),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='情感分析结果表';

CREATE TABLE IF NOT EXISTS public_opinion_monitors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '关联餐厅ID',
    monitor_date DATE NOT NULL COMMENT '监控日期',
    platform ENUM('bilibili', 'xiaohongshu', 'dianping', 'all') NOT NULL COMMENT '平台',
    total_reviews INT DEFAULT 0 COMMENT '总评论数',
    positive_count INT DEFAULT 0 COMMENT '正向评论数',
    negative_count INT DEFAULT 0 COMMENT '负向评论数',
    neutral_count INT DEFAULT 0 COMMENT '中性评论数',
    positive_rate FLOAT DEFAULT 0.0 COMMENT '正向比例',
    negative_rate FLOAT DEFAULT 0.0 COMMENT '负向比例',
    avg_sentiment_score FLOAT DEFAULT 0.0 COMMENT '平均情感分数',
    top_positive_keywords JSON COMMENT '热门正向关键词',
    top_negative_keywords JSON COMMENT '热门负向关键词',
    sentiment_trend VARCHAR(20) COMMENT '情感趋势(rising/falling/stable)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_restaurant_date_platform (restaurant_id, monitor_date, platform),
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_monitor_date (monitor_date DESC),
    INDEX idx_platform (platform),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='舆情监控日统计表';

CREATE TABLE IF NOT EXISTS controversy_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL COMMENT '关联餐厅ID',
    alert_title VARCHAR(200) NOT NULL COMMENT '警示标题',
    alert_type ENUM('sudden_negativity', 'price_discrepancy', 'marketing_bubble', 'service_decline', 'other') NOT NULL COMMENT '警示类型',
    alert_level ENUM('low', 'medium', 'high', 'critical') NOT NULL COMMENT '风险级别',
    description TEXT COMMENT '详细描述',
    trigger_platforms JSON COMMENT '触发平台列表',
    negative_ratio_before FLOAT COMMENT '之前负面比例',
    negative_ratio_after FLOAT COMMENT '之后负面比例',
    negative_ratio_change FLOAT COMMENT '负面比例变化',
    trigger_keywords JSON COMMENT '触发关键词',
    trigger_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '触发时间',
    expire_time DATETIME COMMENT '过期时间',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否活跃',
    related_reviews JSON COMMENT '相关评论ID列表',
    notes TEXT COMMENT '备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_is_active (is_active),
    INDEX idx_alert_level (alert_level),
    INDEX idx_trigger_time (trigger_time DESC),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='争议警示记录表';

CREATE TABLE IF NOT EXISTS cross_platform_stats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT NOT NULL UNIQUE COMMENT '关联餐厅ID',
    bilibili_total_reviews INT DEFAULT 0 COMMENT 'B站总评价数',
    bilibili_positive_count INT DEFAULT 0 COMMENT 'B站正向数',
    bilibili_negative_count INT DEFAULT 0 COMMENT 'B站负向数',
    bilibili_avg_sentiment FLOAT DEFAULT 0.0 COMMENT 'B站平均情感分',
    bilibili_updated_at DATETIME COMMENT 'B站最后更新时间',
    xiaohongshu_total_reviews INT DEFAULT 0 COMMENT '小红书总评价数',
    xiaohongshu_positive_count INT DEFAULT 0 COMMENT '小红书正向数',
    xiaohongshu_negative_count INT DEFAULT 0 COMMENT '小红书负向数',
    xiaohongshu_avg_sentiment FLOAT DEFAULT 0.0 COMMENT '小红书平均情感分',
    xiaohongshu_updated_at DATETIME COMMENT '小红书最后更新时间',
    dianping_total_reviews INT DEFAULT 0 COMMENT '大众点评总评价数',
    dianping_positive_count INT DEFAULT 0 COMMENT '大众点评正向数',
    dianping_negative_count INT DEFAULT 0 COMMENT '大众点评负向数',
    dianping_avg_sentiment FLOAT DEFAULT 0.0 COMMENT '大众点评平均情感分',
    dianping_avg_rating FLOAT DEFAULT 0.0 COMMENT '大众点评平均评分',
    dianping_updated_at DATETIME COMMENT '大众点评最后更新时间',
    total_reviews_all INT DEFAULT 0 COMMENT '全平台总评价数',
    total_positive_all INT DEFAULT 0 COMMENT '全平台正向数',
    total_negative_all INT DEFAULT 0 COMMENT '全平台负向数',
    total_neutral_all INT DEFAULT 0 COMMENT '全平台中性数',
    overall_avg_sentiment FLOAT DEFAULT 0.0 COMMENT '整体平均情感分',
    platform_sentiment_variance FLOAT DEFAULT 0.0 COMMENT '平台间情感方差(越大越可能有营销泡沫)',
    marketing_bubble_risk ENUM('low', 'medium', 'high') DEFAULT 'low' COMMENT '营销泡沫风险',
    price_consistency_score FLOAT DEFAULT 1.0 COMMENT '价格一致性分数(0-1, 越低越不一致)',
    last_monitor_time DATETIME COMMENT '最后监控时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_restaurant_id (restaurant_id),
    INDEX idx_marketing_bubble_risk (marketing_bubble_risk),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='跨平台统计聚合表';

INSERT INTO xiaohongshu_posts (restaurant_id, xhs_note_id, title, content, author_nickname, like_count, comment_count, collect_count, publish_time) VALUES
(1, '660a1b2c000000001a000001', '北京探店｜海底捞服务真的绝了！', '周末和朋友去了三里屯的海底捞，服务真的没得说！小姐姐们都超热情，帮我们剥虾、陪我们聊天，感觉自己像个小公主。火锅味道也很棒，推荐番茄锅底配捞派牛肉，真的超好吃！下次还来！', '美食探店小达人', 2850, 320, 1200, '2024-03-01 14:30:00'),
(1, '660a1b2c000000001a000002', '避雷！海底捞再也不是以前的海底捞了', '今天去了海底捞，感觉服务质量下降了很多。服务员态度一般，叫半天也不过来。最让人生气的是，我们点的毛肚不新鲜，吃起来怪怪的。找服务员反映，结果也只是敷衍了事。以前的海底捞可不是这样的，太失望了！', '真实体验分享', 560, 180, 80, '2024-03-02 10:00:00'),
(8, '660a1b2c000000001a000003', '广州早茶天花板｜点都德真的名不虚传', '作为一个老广，点都德真的是我的心头好！虾饺皇皮薄馅大，一口下去满满的虾仁；凤爪软烂入味，一抿就化；还有红米肠，外软内脆，蘸上花生酱真的绝了！周末人很多，建议早点来排队。', '广州土著美食家', 3200, 450, 1800, '2024-02-28 12:00:00');

INSERT INTO xiaohongshu_comments (post_id, xhs_comment_id, content, author_nickname, like_count, publish_time) VALUES
(1, 'xhs_c_001', '真的超爱海底捞的服务！每次去都有被宠到的感觉～', '爱吃火锅的小猫咪', 120, '2024-03-01 15:00:00'),
(1, 'xhs_c_002', '同意！捞派牛肉真的超级嫩，番茄汤底拌饭也超好吃！', '美食探店小达人', 85, '2024-03-01 15:30:00'),
(2, 'xhs_c_003', '啊？我上周去还挺好的，是不是个别门店的问题？', '火锅爱好者', 45, '2024-03-02 11:00:00'),
(2, 'xhs_c_004', '我也遇到过类似的情况，感觉海底捞确实不如以前了', '真实体验分享', 68, '2024-03-02 11:30:00');

INSERT INTO dianping_reviews (restaurant_id, dp_review_id, shop_name, content, author_nickname, rating, rating_food, rating_environment, rating_service, avg_price_actual, like_count, publish_time) VALUES
(1, 'dp_r_001', '海底捞火锅(三里屯店)', '整体还不错，服务一如既往地好。但今天的毛肚感觉有点不太新鲜，希望店家能够注意一下食材的品质。毕竟价格也不便宜，希望能够物有所值。', '大众点评用户123', 3, 3, 4, 5, 130, 25, '2024-03-01 20:00:00'),
(1, 'dp_r_002', '海底捞火锅(三里屯店)', '非常失望！服务态度差，食材不新鲜，价格还贵。以后再也不会来了！', '真实评价101', 1, 1, 2, 1, 140, 45, '2024-03-02 14:00:00'),
(8, 'dp_r_003', '点都德(北京路店)', '作为一个土生土长的广州人，点都德真的是我从小吃到大的早茶店。虾饺皇、凤爪、红米肠都是必点，味道一如既往地好。环境也很有老广州的特色，推荐给来广州旅游的朋友们！', '广州本地人', 5, 5, 5, 5, 95, 80, '2024-02-28 15:00:00');

INSERT INTO sentiment_analyses (restaurant_id, source_platform, source_id, source_type, content, sentiment_label, sentiment_score, confidence, positive_keywords, negative_keywords, sentiment_dimensions) VALUES
(1, 'xiaohongshu', 1, 'post', '周末和朋友去了三里屯的海底捞，服务真的没得说！小姐姐们都超热情，帮我们剥虾、陪我们聊天，感觉自己像个小公主。火锅味道也很棒，推荐番茄锅底配捞派牛肉，真的超好吃！下次还来！', 'positive', 0.85, 0.92, '["超热情", "服务没得说", "味道很棒", "超好吃"]', '[]', '{"service": {"label": "positive", "score": 0.9}, "food": {"label": "positive", "score": 0.8}, "price": {"label": "neutral", "score": 0.0}, "environment": {"label": "neutral", "score": 0.0}}'),
(1, 'xiaohongshu', 2, 'post', '今天去了海底捞，感觉服务质量下降了很多。服务员态度一般，叫半天也不过来。最让人生气的是，我们点的毛肚不新鲜，吃起来怪怪的。找服务员反映，结果也只是敷衍了事。以前的海底捞可不是这样的，太失望了！', 'negative', -0.75, 0.88, '[]', '["服务质量下降", "态度一般", "不新鲜", "敷衍了事", "太失望"]', '{"service": {"label": "negative", "score": -0.8}, "food": {"label": "negative", "score": -0.7}, "price": {"label": "neutral", "score": 0.0}, "environment": {"label": "neutral", "score": 0.0}}'),
(8, 'xiaohongshu', 3, 'post', '作为一个老广，点都德真的是我的心头好！虾饺皇皮薄馅大，一口下去满满的虾仁；凤爪软烂入味，一抿就化；还有红米肠，外软内脆，蘸上花生酱真的绝了！周末人很多，建议早点来排队。', 'positive', 0.90, 0.95, '["心头好", "皮薄馅大", "满满的虾仁", "软烂入味", "外软内脆", "真的绝了"]', '[]', '{"service": {"label": "neutral", "score": 0.0}, "food": {"label": "positive", "score": 0.95}, "price": {"label": "neutral", "score": 0.0}, "environment": {"label": "neutral", "score": 0.0}}'),
(1, 'dianping', 1, 'review', '整体还不错，服务一如既往地好。但今天的毛肚感觉有点不太新鲜，希望店家能够注意一下食材的品质。毕竟价格也不便宜，希望能够物有所值。', 'neutral', 0.10, 0.85, '["服务一如既往地好"]', '["不太新鲜", "价格也不便宜"]', '{"service": {"label": "positive", "score": 0.5}, "food": {"label": "negative", "score": -0.3}, "price": {"label": "negative", "score": -0.2}, "environment": {"label": "neutral", "score": 0.0}}'),
(1, 'dianping', 2, 'review', '非常失望！服务态度差，食材不新鲜，价格还贵。以后再也不会来了！', 'negative', -0.90, 0.90, '[]', '["非常失望", "服务态度差", "食材不新鲜", "价格还贵"]', '{"service": {"label": "negative", "score": -0.9}, "food": {"label": "negative", "score": -0.85}, "price": {"label": "negative", "score": -0.7}, "environment": {"label": "neutral", "score": 0.0}}');

INSERT INTO public_opinion_monitors (restaurant_id, monitor_date, platform, total_reviews, positive_count, negative_count, neutral_count, positive_rate, negative_rate, avg_sentiment_score, top_positive_keywords, top_negative_keywords, sentiment_trend) VALUES
(1, '2024-02-28', 'all', 15, 10, 2, 3, 0.666, 0.133, 0.45, '["服务好", "味道棒", "热情"]', '[]', 'stable'),
(1, '2024-03-01', 'all', 12, 7, 2, 3, 0.583, 0.167, 0.38, '["服务好", "牛肉嫩"]', '["排队久"]', 'stable'),
(1, '2024-03-02', 'all', 18, 6, 8, 4, 0.333, 0.444, -0.15, '["番茄锅底"]', '["服务差", "不新鲜", "价格贵", "失望"]', 'falling'),
(8, '2024-02-28', 'all', 20, 18, 1, 1, 0.900, 0.050, 0.75, '["虾饺皇", "凤爪", "红米肠", "正宗"]', '["排队久"]', 'stable');

INSERT INTO controversy_alerts (restaurant_id, alert_title, alert_type, alert_level, description, trigger_platforms, negative_ratio_before, negative_ratio_after, negative_ratio_change, trigger_keywords, trigger_time, expire_time, is_active, related_reviews) VALUES
(1, '近期负面评价突增，存在争议风险', 'sudden_negativity', 'high', '近两日该餐厅负面评价比例从13%突增至44%，增幅达238%。主要负面关键词包括：服务差、食材不新鲜、价格贵、失望等。涉及平台：小红书、大众点评。建议谨慎选择。', '["xiaohongshu", "dianping"]', 0.133, 0.444, 0.311, '["服务差", "不新鲜", "价格贵", "失望"]', '2024-03-02 18:00:00', '2024-03-09 18:00:00', 1, '["xhs_note_2", "dp_review_1", "dp_review_2"]'),
(1, '各平台评价差异较大，可能存在营销泡沫', 'marketing_bubble', 'medium', '对比各平台数据发现：B站正面率65%，小红书正面率55%，大众点评正面率仅40%。平台间情感方差达0.18，存在一定营销泡沫风险。建议参考大众点评等更贴近实际消费体验的评价。', '["bilibili", "xiaohongshu", "dianping"]', 0.0, 0.0, 0.0, '["平台差异大", "评价不一致"]', '2024-03-02 18:00:00', '2024-03-09 18:00:00', 1, '[]');

INSERT INTO cross_platform_stats (restaurant_id, bilibili_total_reviews, bilibili_positive_count, bilibili_negative_count, bilibili_avg_sentiment, xiaohongshu_total_reviews, xiaohongshu_positive_count, xiaohongshu_negative_count, xiaohongshu_avg_sentiment, dianping_total_reviews, dianping_positive_count, dianping_negative_count, dianping_avg_sentiment, dianping_avg_rating, total_reviews_all, total_positive_all, total_negative_all, total_neutral_all, overall_avg_sentiment, platform_sentiment_variance, marketing_bubble_risk, price_consistency_score, last_monitor_time) VALUES
(1, 45, 29, 8, 0.45, 28, 15, 10, 0.20, 18, 7, 8, -0.05, 3.2, 91, 51, 26, 14, 0.20, 0.18, 'medium', 0.85, '2024-03-02 18:00:00'),
(8, 35, 32, 2, 0.75, 42, 38, 3, 0.70, 58, 55, 2, 0.80, 4.8, 135, 125, 7, 3, 0.75, 0.03, 'low', 0.95, '2024-03-02 18:00:00');

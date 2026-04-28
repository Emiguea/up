from datetime import datetime
from app import db

class UpUser(db.Model):
    __tablename__ = 'up_users'
    
    id = db.Column(db.Integer, primary_key=True)
    mid = db.Column(db.BigInteger, unique=True, nullable=False, comment='UP主UID')
    name = db.Column(db.String(100), nullable=False, comment='UP主名称')
    avatar = db.Column(db.String(500), comment='头像URL')
    signature = db.Column(db.Text, comment='签名')
    follower_count = db.Column(db.Integer, default=0, comment='粉丝数')
    video_count = db.Column(db.Integer, default=0, comment='视频数')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    videos = db.relationship('Video', backref='up_user', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'mid': self.mid,
            'name': self.name,
            'avatar': self.avatar,
            'signature': self.signature,
            'follower_count': self.follower_count,
            'video_count': self.video_count
        }

class Video(db.Model):
    __tablename__ = 'videos'
    
    id = db.Column(db.Integer, primary_key=True)
    bvid = db.Column(db.String(20), unique=True, nullable=False, comment='视频BV号')
    aid = db.Column(db.BigInteger, unique=True, comment='视频AV号')
    up_mid = db.Column(db.BigInteger, db.ForeignKey('up_users.mid'), nullable=False)
    title = db.Column(db.String(200), nullable=False, comment='视频标题')
    description = db.Column(db.Text, comment='视频简介')
    cover = db.Column(db.String(500), comment='封面URL')
    duration = db.Column(db.Integer, default=0, comment='时长(秒)')
    view_count = db.Column(db.Integer, default=0, comment='播放量')
    like_count = db.Column(db.Integer, default=0, comment='点赞数')
    danmaku_count = db.Column(db.Integer, default=0, comment='弹幕数')
    comment_count = db.Column(db.Integer, default=0, comment='评论数')
    collect_count = db.Column(db.Integer, default=0, comment='收藏数')
    share_count = db.Column(db.Integer, default=0, comment='分享数')
    publish_time = db.Column(db.DateTime, comment='发布时间')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    video_restaurants = db.relationship('VideoRestaurant', backref='video', lazy='dynamic')
    danmakus = db.relationship('Danmaku', backref='video', lazy='dynamic')
    comments = db.relationship('Comment', backref='video', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'bvid': self.bvid,
            'aid': self.aid,
            'up_mid': self.up_mid,
            'title': self.title,
            'description': self.description,
            'cover': self.cover,
            'duration': self.duration,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'danmaku_count': self.danmaku_count,
            'comment_count': self.comment_count,
            'collect_count': self.collect_count,
            'share_count': self.share_count,
            'publish_time': self.publish_time.isoformat() if self.publish_time else None,
            'video_url': f'https://www.bilibili.com/video/{self.bvid}'
        }

class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, comment='餐厅名称')
    city = db.Column(db.String(50), comment='城市')
    address = db.Column(db.String(500), comment='详细地址')
    latitude = db.Column(db.Float, comment='纬度')
    longitude = db.Column(db.Float, comment='经度')
    cuisine = db.Column(db.String(100), comment='菜系')
    price_range = db.Column(db.String(50), comment='价格区间')
    avg_price = db.Column(db.Float, comment='人均价格')
    rating = db.Column(db.Float, default=0.0, comment='评分')
    total_view_count = db.Column(db.BigInteger, default=0, comment='总播放量')
    total_like_count = db.Column(db.BigInteger, default=0, comment='总点赞数')
    mention_count = db.Column(db.Integer, default=0, comment='提及次数')
    hot_score = db.Column(db.Float, default=0.0, comment='热度分数')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    video_restaurants = db.relationship('VideoRestaurant', backref='restaurant', lazy='dynamic')
    feedbacks = db.relationship('UserFeedback', backref='restaurant', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'city': self.city,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'cuisine': self.cuisine,
            'price_range': self.price_range,
            'avg_price': self.avg_price,
            'rating': self.rating,
            'total_view_count': self.total_view_count,
            'total_like_count': self.total_like_count,
            'mention_count': self.mention_count,
            'hot_score': self.hot_score
        }

class VideoRestaurant(db.Model):
    __tablename__ = 'video_restaurants'
    
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    mention_count_in_video = db.Column(db.Integer, default=0, comment='该视频中提及次数')
    extracted_from = db.Column(db.String(50), comment='提取来源: title/description/danmaku/comment')
    confidence = db.Column(db.Float, default=0.0, comment='置信度')
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    __table_args__ = (
        db.UniqueConstraint('video_id', 'restaurant_id'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'video_id': self.video_id,
            'restaurant_id': self.restaurant_id,
            'mention_count_in_video': self.mention_count_in_video,
            'extracted_from': self.extracted_from,
            'confidence': self.confidence
        }

class Danmaku(db.Model):
    __tablename__ = 'danmakus'
    
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    content = db.Column(db.Text, nullable=False, comment='弹幕内容')
    send_time = db.Column(db.Float, comment='发送时间点(秒)')
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'video_id': self.video_id,
            'content': self.content,
            'send_time': self.send_time
        }

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    rpid = db.Column(db.BigInteger, unique=True, comment='评论ID')
    user_mid = db.Column(db.BigInteger, comment='用户UID')
    user_name = db.Column(db.String(100), comment='用户名')
    content = db.Column(db.Text, nullable=False, comment='评论内容')
    like_count = db.Column(db.Integer, default=0, comment='点赞数')
    reply_count = db.Column(db.Integer, default=0, comment='回复数')
    publish_time = db.Column(db.DateTime, comment='发布时间')
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'video_id': self.video_id,
            'rpid': self.rpid,
            'user_mid': self.user_mid,
            'user_name': self.user_name,
            'content': self.content,
            'like_count': self.like_count,
            'reply_count': self.reply_count,
            'publish_time': self.publish_time.isoformat() if self.publish_time else None
        }

class UserFeedback(db.Model):
    __tablename__ = 'user_feedbacks'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    user_name = db.Column(db.String(100), comment='用户名称')
    rating = db.Column(db.Float, comment='评分(1-5)')
    content = db.Column(db.Text, comment='反馈内容')
    check_in_date = db.Column(db.Date, comment='打卡日期')
    avg_price_actual = db.Column(db.Float, comment='实际人均消费')
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'user_name': self.user_name,
            'rating': self.rating,
            'content': self.content,
            'check_in_date': self.check_in_date.isoformat() if self.check_in_date else None,
            'avg_price_actual': self.avg_price_actual,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class PlatformType:
    BILIBILI = 'bilibili'
    XIAOHONGSHU = 'xiaohongshu'
    DIANPING = 'dianping'
    
    @classmethod
    def get_all(cls):
        return [cls.BILIBILI, cls.XIAOHONGSHU, cls.DIANPING]

class XiaohongshuPost(db.Model):
    __tablename__ = 'xiaohongshu_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID')
    note_id = db.Column(db.String(50), unique=True, comment='小红书笔记ID')
    user_id = db.Column(db.String(50), comment='用户ID')
    user_name = db.Column(db.String(100), comment='用户名')
    user_avatar = db.Column(db.String(500), comment='用户头像')
    title = db.Column(db.String(200), comment='笔记标题')
    content = db.Column(db.Text, comment='笔记内容')
    image_urls = db.Column(db.Text, comment='图片URL列表(JSON)')
    like_count = db.Column(db.Integer, default=0, comment='点赞数')
    collect_count = db.Column(db.Integer, default=0, comment='收藏数')
    comment_count = db.Column(db.Integer, default=0, comment='评论数')
    share_count = db.Column(db.Integer, default=0, comment='分享数')
    publish_time = db.Column(db.DateTime, comment='发布时间')
    sentiment_score = db.Column(db.Float, default=0.5, comment='情感分数(0-1)')
    sentiment_label = db.Column(db.String(20), default='neutral', comment='情感标签: positive/negative/neutral')
    keyword_matches = db.Column(db.Text, comment='匹配到的关键词(JSON)')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    restaurant = db.relationship('Restaurant', backref='xiaohongshu_posts', lazy='joined')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'note_id': self.note_id,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'user_avatar': self.user_avatar,
            'title': self.title,
            'content': self.content,
            'image_urls': self.image_urls,
            'like_count': self.like_count,
            'collect_count': self.collect_count,
            'comment_count': self.comment_count,
            'share_count': self.share_count,
            'publish_time': self.publish_time.isoformat() if self.publish_time else None,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'keyword_matches': self.keyword_matches,
            'platform': PlatformType.XIAOHONGSHU,
            'post_url': f'https://www.xiaohongshu.com/explore/{self.note_id}' if self.note_id else None
        }

class DianpingReview(db.Model):
    __tablename__ = 'dianping_reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID')
    review_id = db.Column(db.String(50), unique=True, comment='大众点评评论ID')
    shop_id = db.Column(db.String(50), comment='店铺ID')
    shop_name = db.Column(db.String(200), comment='店铺名称')
    user_id = db.Column(db.String(50), comment='用户ID')
    user_name = db.Column(db.String(100), comment='用户名')
    user_avatar = db.Column(db.String(500), comment='用户头像')
    user_level = db.Column(db.String(50), comment='用户等级')
    content = db.Column(db.Text, comment='评论内容')
    image_urls = db.Column(db.Text, comment='图片URL列表(JSON)')
    rating = db.Column(db.Float, default=0.0, comment='总评分')
    taste_rating = db.Column(db.Float, comment='口味评分')
    environment_rating = db.Column(db.Float, comment='环境评分')
    service_rating = db.Column(db.Float, comment='服务评分')
    avg_price = db.Column(db.Float, comment='人均消费')
    like_count = db.Column(db.Integer, default=0, comment='点赞数')
    reply_count = db.Column(db.Integer, default=0, comment='回复数')
    publish_time = db.Column(db.DateTime, comment='发布时间')
    sentiment_score = db.Column(db.Float, default=0.5, comment='情感分数(0-1)')
    sentiment_label = db.Column(db.String(20), default='neutral', comment='情感标签: positive/negative/neutral')
    keyword_matches = db.Column(db.Text, comment='匹配到的关键词(JSON)')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    restaurant = db.relationship('Restaurant', backref='dianping_reviews', lazy='joined')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'review_id': self.review_id,
            'shop_id': self.shop_id,
            'shop_name': self.shop_name,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'user_avatar': self.user_avatar,
            'user_level': self.user_level,
            'content': self.content,
            'image_urls': self.image_urls,
            'rating': self.rating,
            'taste_rating': self.taste_rating,
            'environment_rating': self.environment_rating,
            'service_rating': self.service_rating,
            'avg_price': self.avg_price,
            'like_count': self.like_count,
            'reply_count': self.reply_count,
            'publish_time': self.publish_time.isoformat() if self.publish_time else None,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'keyword_matches': self.keyword_matches,
            'platform': PlatformType.DIANPING
        }

class SentimentAnalysis(db.Model):
    __tablename__ = 'sentiment_analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID')
    platform = db.Column(db.String(20), nullable=False, comment='平台: bilibili/xiaohongshu/dianping')
    source_id = db.Column(db.BigInteger, comment='来源内容ID')
    source_type = db.Column(db.String(50), comment='来源类型: comment/review/post')
    text_content = db.Column(db.Text, comment='分析的文本内容')
    sentiment_score = db.Column(db.Float, default=0.5, comment='情感分数(0-1, 越接近1越正面)')
    sentiment_label = db.Column(db.String(20), default='neutral', comment='情感标签: positive/negative/neutral/mixed')
    positive_keywords = db.Column(db.Text, comment='正面关键词(JSON)')
    negative_keywords = db.Column(db.Text, comment='负面关键词(JSON)')
    neutral_keywords = db.Column(db.Text, comment='中性关键词(JSON)')
    confidence = db.Column(db.Float, default=0.0, comment='分析置信度')
    model_used = db.Column(db.String(50), default='rule_based', comment='使用的模型')
    analyzed_at = db.Column(db.DateTime, default=datetime.now)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    restaurant = db.relationship('Restaurant', backref='sentiment_analyses', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'platform': self.platform,
            'source_id': self.source_id,
            'source_type': self.source_type,
            'text_content': self.text_content,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'positive_keywords': self.positive_keywords,
            'negative_keywords': self.negative_keywords,
            'neutral_keywords': self.neutral_keywords,
            'confidence': self.confidence,
            'model_used': self.model_used,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None
        }

class PublicOpinionMonitor(db.Model):
    __tablename__ = 'public_opinion_monitors'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID')
    monitor_date = db.Column(db.Date, nullable=False, comment='监控日期')
    platform = db.Column(db.String(20), nullable=False, comment='平台')
    
    total_count = db.Column(db.Integer, default=0, comment='总评论/笔记数')
    positive_count = db.Column(db.Integer, default=0, comment='正面数量')
    negative_count = db.Column(db.Integer, default=0, comment='负面数量')
    neutral_count = db.Column(db.Integer, default=0, comment='中性数量')
    
    positive_ratio = db.Column(db.Float, default=0.0, comment='正面比例')
    negative_ratio = db.Column(db.Float, default=0.0, comment='负面比例')
    neutral_ratio = db.Column(db.Float, default=0.0, comment='中性比例')
    
    avg_sentiment_score = db.Column(db.Float, default=0.5, comment='平均情感分数')
    
    hot_keywords = db.Column(db.Text, comment='热门关键词(JSON)')
    negative_keywords = db.Column(db.Text, comment='负面关键词(JSON)')
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    __table_args__ = (
        db.UniqueConstraint('restaurant_id', 'monitor_date', 'platform'),
    )
    
    restaurant = db.relationship('Restaurant', backref='opinion_monitors', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'monitor_date': self.monitor_date.isoformat() if self.monitor_date else None,
            'platform': self.platform,
            'total_count': self.total_count,
            'positive_count': self.positive_count,
            'negative_count': self.negative_count,
            'neutral_count': self.neutral_count,
            'positive_ratio': self.positive_ratio,
            'negative_ratio': self.negative_ratio,
            'neutral_ratio': self.neutral_ratio,
            'avg_sentiment_score': self.avg_sentiment_score,
            'hot_keywords': self.hot_keywords,
            'negative_keywords': self.negative_keywords
        }

class ControversyAlert(db.Model):
    __tablename__ = 'controversy_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID')
    
    alert_type = db.Column(db.String(50), nullable=False, comment='警示类型: negative_surge/price_inconsistency/fake_review/service_complaint')
    alert_level = db.Column(db.String(20), default='medium', comment='警示级别: low/medium/high/critical')
    alert_title = db.Column(db.String(200), comment='警示标题')
    alert_description = db.Column(db.Text, comment='警示描述')
    
    platform = db.Column(db.String(20), comment='涉及平台')
    
    negative_ratio = db.Column(db.Float, comment='负面比例')
    negative_ratio_change = db.Column(db.Float, comment='负面比例变化(相比历史)')
    negative_count = db.Column(db.Integer, comment='负面评论数')
    
    trigger_keywords = db.Column(db.Text, comment='触发关键词(JSON)')
    sample_reviews = db.Column(db.Text, comment='样本评论(JSON)')
    
    start_date = db.Column(db.Date, comment='争议开始日期')
    end_date = db.Column(db.Date, comment='争议结束日期(如已解决)')
    
    is_active = db.Column(db.Boolean, default=True, comment='是否活跃')
    resolution_status = db.Column(db.String(50), default='pending', comment='处理状态: pending/monitoring/resolved')
    resolution_notes = db.Column(db.Text, comment='处理备注')
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    restaurant = db.relationship('Restaurant', backref='controversy_alerts', lazy='joined')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'alert_type': self.alert_type,
            'alert_level': self.alert_level,
            'alert_title': self.alert_title,
            'alert_description': self.alert_description,
            'platform': self.platform,
            'negative_ratio': self.negative_ratio,
            'negative_ratio_change': self.negative_ratio_change,
            'negative_count': self.negative_count,
            'trigger_keywords': self.trigger_keywords,
            'sample_reviews': self.sample_reviews,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_active': self.is_active,
            'resolution_status': self.resolution_status,
            'resolution_notes': self.resolution_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class CrossPlatformStats(db.Model):
    __tablename__ = 'cross_platform_stats'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False, comment='餐厅ID', unique=True)
    
    total_reviews_all = db.Column(db.Integer, default=0, comment='全平台总评论数')
    total_positive_all = db.Column(db.Integer, default=0, comment='全平台正面数')
    total_negative_all = db.Column(db.Integer, default=0, comment='全平台负面数')
    total_neutral_all = db.Column(db.Integer, default=0, comment='全平台中性数')
    
    avg_sentiment_all = db.Column(db.Float, default=0.5, comment='全平台平均情感分数')
    avg_rating_all = db.Column(db.Float, default=0.0, comment='全平台平均评分')
    
    bilibili_review_count = db.Column(db.Integer, default=0, comment='B站评论数')
    bilibili_positive_ratio = db.Column(db.Float, default=0.0, comment='B站正面比例')
    bilibili_avg_sentiment = db.Column(db.Float, default=0.5, comment='B站平均情感')
    
    xiaohongshu_post_count = db.Column(db.Integer, default=0, comment='小红书笔记数')
    xiaohongshu_positive_ratio = db.Column(db.Float, default=0.0, comment='小红书正面比例')
    xiaohongshu_avg_sentiment = db.Column(db.Float, default=0.5, comment='小红书平均情感')
    
    dianping_review_count = db.Column(db.Integer, default=0, comment='大众点评评论数')
    dianping_positive_ratio = db.Column(db.Float, default=0.0, comment='大众点评正面比例')
    dianping_avg_sentiment = db.Column(db.Float, default=0.5, comment='大众点评平均情感')
    dianping_avg_rating = db.Column(db.Float, default=0.0, comment='大众点评平均评分')
    
    has_active_alert = db.Column(db.Boolean, default=False, comment='是否有活跃警示')
    active_alert_level = db.Column(db.String(20), comment='活跃警示级别')
    active_alert_type = db.Column(db.String(50), comment='活跃警示类型')
    
    marketing_bubble_risk = db.Column(db.Float, default=0.0, comment='营销泡沫风险指数(0-1)')
    price_consistency_score = db.Column(db.Float, default=1.0, comment='价格一致性分数')
    
    last_updated = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    restaurant = db.relationship('Restaurant', backref='cross_platform_stats', uselist=False, lazy='joined')
    
    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'total_reviews_all': self.total_reviews_all,
            'total_positive_all': self.total_positive_all,
            'total_negative_all': self.total_negative_all,
            'total_neutral_all': self.total_neutral_all,
            'avg_sentiment_all': self.avg_sentiment_all,
            'avg_rating_all': self.avg_rating_all,
            'bilibili': {
                'review_count': self.bilibili_review_count,
                'positive_ratio': self.bilibili_positive_ratio,
                'avg_sentiment': self.bilibili_avg_sentiment
            },
            'xiaohongshu': {
                'post_count': self.xiaohongshu_post_count,
                'positive_ratio': self.xiaohongshu_positive_ratio,
                'avg_sentiment': self.xiaohongshu_avg_sentiment
            },
            'dianping': {
                'review_count': self.dianping_review_count,
                'positive_ratio': self.dianping_positive_ratio,
                'avg_sentiment': self.dianping_avg_sentiment,
                'avg_rating': self.dianping_avg_rating
            },
            'has_active_alert': self.has_active_alert,
            'active_alert_level': self.active_alert_level,
            'active_alert_type': self.active_alert_type,
            'marketing_bubble_risk': self.marketing_bubble_risk,
            'price_consistency_score': self.price_consistency_score,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }

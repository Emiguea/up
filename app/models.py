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

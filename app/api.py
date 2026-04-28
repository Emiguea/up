from flask import Blueprint, request, jsonify
from app.models import (
    Restaurant, Video, UpUser, VideoRestaurant, UserFeedback,
    PlatformType, XiaohongshuPost, DianpingReview,
    CrossPlatformStats, ControversyAlert, PublicOpinionMonitor,
    SentimentAnalysis, Video, Comment
)
from app import db
from config import Config

api_bp = Blueprint('api', __name__)

@api_bp.route('/restaurants', methods=['GET'])
def get_restaurants():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    city = request.args.get('city', '')
    cuisine = request.args.get('cuisine', '')
    price_range = request.args.get('price_range', '')
    keyword = request.args.get('keyword', '')
    sort_by = request.args.get('sort_by', 'hot_score')
    
    query = Restaurant.query
    
    if city:
        query = query.filter(Restaurant.city == city)
    if cuisine:
        query = query.filter(Restaurant.cuisine == cuisine)
    if price_range:
        if price_range == '0-50':
            query = query.filter(Restaurant.avg_price < 50)
        elif price_range == '50-100':
            query = query.filter(Restaurant.avg_price.between(50, 100))
        elif price_range == '100-200':
            query = query.filter(Restaurant.avg_price.between(100, 200))
        elif price_range == '200-500':
            query = query.filter(Restaurant.avg_price.between(200, 500))
        elif price_range == '500+':
            query = query.filter(Restaurant.avg_price >= 500)
    if keyword:
        query = query.filter(Restaurant.name.like(f'%{keyword}%'))
    
    if sort_by == 'hot_score':
        query = query.order_by(Restaurant.hot_score.desc())
    elif sort_by == 'view_count':
        query = query.order_by(Restaurant.total_view_count.desc())
    elif sort_by == 'like_count':
        query = query.order_by(Restaurant.total_like_count.desc())
    elif sort_by == 'mention_count':
        query = query.order_by(Restaurant.mention_count.desc())
    elif sort_by == 'price_asc':
        query = query.order_by(Restaurant.avg_price.asc())
    elif sort_by == 'price_desc':
        query = query.order_by(Restaurant.avg_price.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': {
            'restaurants': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })

@api_bp.route('/restaurants/<int:id>', methods=['GET'])
def get_restaurant(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    video_restaurants = VideoRestaurant.query.filter_by(
        restaurant_id=id
    ).join(Video).order_by(Video.view_count.desc()).all()
    
    videos = []
    for vr in video_restaurants:
        video = Video.query.get(vr.video_id)
        up_user = UpUser.query.filter_by(mid=video.up_mid).first()
        videos.append({
            **video.to_dict(),
            'up_user': up_user.to_dict() if up_user else None,
            'mention_count': vr.mention_count_in_video
        })
    
    feedbacks = UserFeedback.query.filter_by(
        restaurant_id=id
    ).order_by(UserFeedback.created_at.desc()).limit(20).all()
    
    return jsonify({
        'success': True,
        'data': {
            'restaurant': restaurant.to_dict(),
            'videos': videos,
            'feedbacks': [f.to_dict() for f in feedbacks]
        }
    })

@api_bp.route('/videos/<bvid>', methods=['GET'])
def get_video(bvid):
    video = Video.query.filter_by(bvid=bvid).first_or_404()
    up_user = UpUser.query.filter_by(mid=video.up_mid).first()
    
    video_restaurants = VideoRestaurant.query.filter_by(
        video_id=video.id
    ).join(Restaurant).order_by(VideoRestaurant.mention_count_in_video.desc()).all()
    
    restaurants = []
    for vr in video_restaurants:
        restaurant = Restaurant.query.get(vr.restaurant_id)
        restaurants.append({
            **restaurant.to_dict(),
            'mention_count': vr.mention_count_in_video
        })
    
    return jsonify({
        'success': True,
        'data': {
            'video': video.to_dict(),
            'up_user': up_user.to_dict() if up_user else None,
            'restaurants': restaurants
        }
    })

@api_bp.route('/cities', methods=['GET'])
def get_cities():
    cities = db.session.query(Restaurant.city).distinct().all()
    cities = [c[0] for c in cities if c[0]]
    
    return jsonify({
        'success': True,
        'data': {
            'cities': cities
        }
    })

@api_bp.route('/cuisines', methods=['GET'])
def get_cuisines():
    return jsonify({
        'success': True,
        'data': {
            'cuisines': Config.CUISINES
        }
    })

@api_bp.route('/price-ranges', methods=['GET'])
def get_price_ranges():
    return jsonify({
        'success': True,
        'data': {
            'price_ranges': [{'value': r[0], 'label': r[1]} for r in Config.PRICE_RANGES]
        }
    })

@api_bp.route('/feedback/<int:restaurant_id>', methods=['POST'])
def post_feedback(restaurant_id):
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    
    data = request.get_json()
    
    feedback = UserFeedback(
        restaurant_id=restaurant_id,
        user_name=data.get('user_name', '匿名用户'),
        rating=data.get('rating'),
        content=data.get('content', ''),
        avg_price_actual=data.get('avg_price_actual')
    )
    
    db.session.add(feedback)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'data': feedback.to_dict()
    }), 201

@api_bp.route('/top/<int:limit>', methods=['GET'])
def get_top_restaurants(limit):
    city = request.args.get('city', '')
    cuisine = request.args.get('cuisine', '')
    
    query = Restaurant.query
    
    if city:
        query = query.filter(Restaurant.city == city)
    if cuisine:
        query = query.filter(Restaurant.cuisine == cuisine)
    
    restaurants = query.order_by(Restaurant.hot_score.desc()).limit(limit).all()
    
    return jsonify({
        'success': True,
        'data': {
            'restaurants': [r.to_dict() for r in restaurants]
        }
    })

@api_bp.route('/restaurants/<int:id>/cross-platform-stats', methods=['GET'])
def get_restaurant_cross_platform_stats(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    stats = CrossPlatformStats.query.filter_by(restaurant_id=id).first()
    
    active_alerts = ControversyAlert.query.filter_by(
        restaurant_id=id,
        is_active=True
    ).all()
    
    return jsonify({
        'success': True,
        'data': {
            'restaurant': restaurant.to_dict(),
            'cross_platform_stats': stats.to_dict() if stats else None,
            'active_alerts': [a.to_dict() for a in active_alerts],
            'has_active_alert': len(active_alerts) > 0
        }
    })

@api_bp.route('/restaurants/<int:id>/xiaohongshu-posts', methods=['GET'])
def get_restaurant_xiaohongshu_posts(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sentiment_filter = request.args.get('sentiment', '')
    
    query = XiaohongshuPost.query.filter_by(restaurant_id=id)
    
    if sentiment_filter in ['positive', 'negative', 'neutral']:
        query = query.filter_by(sentiment_label=sentiment_filter)
    
    query = query.order_by(XiaohongshuPost.publish_time.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': {
            'posts': [p.to_dict() for p in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })

@api_bp.route('/restaurants/<int:id>/dianping-reviews', methods=['GET'])
def get_restaurant_dianping_reviews(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sentiment_filter = request.args.get('sentiment', '')
    rating_filter = request.args.get('rating', '', type=int)
    
    query = DianpingReview.query.filter_by(restaurant_id=id)
    
    if sentiment_filter in ['positive', 'negative', 'neutral']:
        query = query.filter_by(sentiment_label=sentiment_filter)
    
    if rating_filter:
        query = query.filter(DianpingReview.rating >= rating_filter)
    
    query = query.order_by(DianpingReview.publish_time.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': {
            'reviews': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })

@api_bp.route('/restaurants/<int:id>/sentiment-summary', methods=['GET'])
def get_restaurant_sentiment_summary(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    from nlp.sentiment_analyzer import SentimentAnalyzer
    analyzer = SentimentAnalyzer()
    
    all_texts = []
    
    xhs_posts = XiaohongshuPost.query.filter_by(restaurant_id=id).all()
    for post in xhs_posts:
        text = f"{post.title or ''} {post.content or ''}"
        all_texts.append(text)
    
    dp_reviews = DianpingReview.query.filter_by(restaurant_id=id).all()
    for review in dp_reviews:
        all_texts.append(review.content)
    
    video_ids = db.session.query(VideoRestaurant.video_id).filter(
        VideoRestaurant.restaurant_id == id
    ).all()
    video_ids = [v[0] for v in video_ids]
    
    if video_ids:
        comments = Comment.query.filter(Comment.video_id.in_(video_ids)).all()
        for comment in comments:
            all_texts.append(comment.content)
    
    if all_texts:
        summary = analyzer.get_sentiment_summary(all_texts)
    else:
        summary = {
            'total_count': 0,
            'positive_count': 0,
            'negative_count': 0,
            'neutral_count': 0,
            'positive_ratio': 0.0,
            'negative_ratio': 0.0,
            'neutral_ratio': 0.0,
            'avg_sentiment_score': 0.5,
            'top_positive_keywords': [],
            'top_negative_keywords': [],
            'aspect_summary': {}
        }
    
    platform_breakdown = {
        'bilibili': {'count': 0, 'positive_ratio': 0.0},
        'xiaohongshu': {'count': len(xhs_posts), 'positive_ratio': 0.0},
        'dianping': {'count': len(dp_reviews), 'positive_ratio': 0.0}
    }
    
    if xhs_posts:
        positive = sum(1 for p in xhs_posts if p.sentiment_label == 'positive')
        platform_breakdown['xiaohongshu']['positive_ratio'] = positive / len(xhs_posts)
    
    if dp_reviews:
        positive = sum(1 for r in dp_reviews if r.sentiment_label == 'positive')
        platform_breakdown['dianping']['positive_ratio'] = positive / len(dp_reviews)
    
    active_alerts = ControversyAlert.query.filter_by(
        restaurant_id=id,
        is_active=True
    ).all()
    
    stats = CrossPlatformStats.query.filter_by(restaurant_id=id).first()
    
    return jsonify({
        'success': True,
        'data': {
            'restaurant_id': id,
            'restaurant_name': restaurant.name,
            'sentiment_summary': summary,
            'platform_breakdown': platform_breakdown,
            'active_alerts': [a.to_dict() for a in active_alerts],
            'has_active_alert': len(active_alerts) > 0,
            'cross_platform_stats': stats.to_dict() if stats else None
        }
    })

@api_bp.route('/restaurants/<int:id>/controversy-alerts', methods=['GET'])
def get_restaurant_controversy_alerts(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    include_resolved = request.args.get('include_resolved', 'false').lower() == 'true'
    
    query = ControversyAlert.query.filter_by(restaurant_id=id)
    
    if not include_resolved:
        query = query.filter_by(is_active=True)
    
    query = query.order_by(ControversyAlert.created_at.desc())
    
    alerts = query.all()
    
    return jsonify({
        'success': True,
        'data': {
            'alerts': [a.to_dict() for a in alerts],
            'active_count': sum(1 for a in alerts if a.is_active),
            'resolved_count': sum(1 for a in alerts if not a.is_active)
        }
    })

@api_bp.route('/restaurants/controversy-alerts/active', methods=['GET'])
def get_active_controversy_alerts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    alert_level = request.args.get('level', '')
    alert_type = request.args.get('type', '')
    
    query = ControversyAlert.query.filter_by(is_active=True)
    
    if alert_level in ['low', 'medium', 'high', 'critical']:
        query = query.filter_by(alert_level=alert_level)
    
    if alert_type:
        query = query.filter_by(alert_type=alert_type)
    
    query = query.order_by(ControversyAlert.alert_level.desc(), ControversyAlert.created_at.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    results = []
    for alert in pagination.items:
        restaurant = Restaurant.query.get(alert.restaurant_id)
        results.append({
            **alert.to_dict(),
            'restaurant_name': restaurant.name if restaurant else None,
            'restaurant_city': restaurant.city if restaurant else None
        })
    
    return jsonify({
        'success': True,
        'data': {
            'alerts': results,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })

@api_bp.route('/restaurants/<int:id>/opinion-monitor-history', methods=['GET'])
def get_restaurant_opinion_monitor_history(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    days = request.args.get('days', 30, type=int)
    platform = request.args.get('platform', '')
    
    from datetime import date, timedelta
    
    start_date = date.today() - timedelta(days=days)
    
    query = PublicOpinionMonitor.query.filter(
        PublicOpinionMonitor.restaurant_id == id,
        PublicOpinionMonitor.monitor_date >= start_date
    )
    
    if platform:
        query = query.filter_by(platform=platform)
    
    query = query.order_by(PublicOpinionMonitor.monitor_date.desc())
    
    records = query.all()
    
    return jsonify({
        'success': True,
        'data': {
            'restaurant_id': id,
            'restaurant_name': restaurant.name,
            'history_days': days,
            'records': [r.to_dict() for r in records]
        }
    })

@api_bp.route('/alert-types', methods=['GET'])
def get_alert_types():
    alert_types = [
        {'value': 'negative_surge', 'label': '负面评价突增', 'description': '近期负面评价比例显著上升'},
        {'value': 'price_inconsistency', 'label': '价格信息不一致', 'description': '不同平台或用户反馈的价格差异较大'},
        {'value': 'fake_review', 'label': '疑似虚假评价/营销泡沫', 'description': '各平台评价差异大，疑似营销注水'},
        {'value': 'service_complaint', 'label': '服务投诉集中', 'description': '服务类负面评价集中出现'}
    ]
    
    alert_levels = [
        {'value': 'low', 'label': '低风险', 'color': '#17a2b8'},
        {'value': 'medium', 'label': '中等风险', 'color': '#ffc107'},
        {'value': 'high', 'label': '高风险', 'color': '#fd7e14'},
        {'value': 'critical', 'label': '严重风险', 'color': '#dc3545'}
    ]
    
    return jsonify({
        'success': True,
        'data': {
            'alert_types': alert_types,
            'alert_levels': alert_levels
        }
    })

@api_bp.route('/platforms', methods=['GET'])
def get_platforms():
    platforms = [
        {'value': 'bilibili', 'label': '哔哩哔哩', 'icon': 'bi-play-btn-fill', 'color': '#fb7299'},
        {'value': 'xiaohongshu', 'label': '小红书', 'icon': 'bi-bookmark-heart-fill', 'color': '#ff2442'},
        {'value': 'dianping', 'label': '大众点评', 'icon': 'bi-star-fill', 'color': '#ff6600'}
    ]
    
    return jsonify({
        'success': True,
        'data': {
            'platforms': platforms
        }
    })

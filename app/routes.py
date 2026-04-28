from flask import Blueprint, render_template, request, redirect, url_for
from app.models import (
    Restaurant, Video, UpUser, VideoRestaurant, UserFeedback,
    CrossPlatformStats, ControversyAlert, XiaohongshuPost, DianpingReview
)
from app import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    restaurants = Restaurant.query.order_by(Restaurant.hot_score.desc()).limit(20).all()
    cities = db.session.query(Restaurant.city).distinct().all()
    cities = [c[0] for c in cities if c[0]]
    
    restaurant_ids = [r.id for r in restaurants]
    active_alerts = ControversyAlert.query.filter(
        ControversyAlert.restaurant_id.in_(restaurant_ids),
        ControversyAlert.is_active == True
    ).all()
    
    alerts_by_restaurant = {}
    for alert in active_alerts:
        if alert.restaurant_id not in alerts_by_restaurant:
            alerts_by_restaurant[alert.restaurant_id] = []
        alerts_by_restaurant[alert.restaurant_id].append(alert)
    
    return render_template('index.html', 
                         restaurants=restaurants,
                         cities=cities,
                         alerts_by_restaurant=alerts_by_restaurant)

@main_bp.route('/search')
def search():
    city = request.args.get('city', '')
    cuisine = request.args.get('cuisine', '')
    price_range = request.args.get('price_range', '')
    keyword = request.args.get('keyword', '')
    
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
    
    restaurants = query.order_by(Restaurant.hot_score.desc()).all()
    
    cities = db.session.query(Restaurant.city).distinct().all()
    cities = [c[0] for c in cities if c[0]]
    
    restaurant_ids = [r.id for r in restaurants]
    if restaurant_ids:
        active_alerts = ControversyAlert.query.filter(
            ControversyAlert.restaurant_id.in_(restaurant_ids),
            ControversyAlert.is_active == True
        ).all()
        
        alerts_by_restaurant = {}
        for alert in active_alerts:
            if alert.restaurant_id not in alerts_by_restaurant:
                alerts_by_restaurant[alert.restaurant_id] = []
            alerts_by_restaurant[alert.restaurant_id].append(alert)
    else:
        alerts_by_restaurant = {}
    
    return render_template('search.html',
                         restaurants=restaurants,
                         cities=cities,
                         current_city=city,
                         current_cuisine=cuisine,
                         current_price_range=price_range,
                         current_keyword=keyword,
                         alerts_by_restaurant=alerts_by_restaurant)

@main_bp.route('/restaurant/<int:id>')
def restaurant_detail(id):
    restaurant = Restaurant.query.get_or_404(id)
    
    video_restaurants = VideoRestaurant.query.filter_by(
        restaurant_id=id
    ).join(Video).order_by(Video.view_count.desc()).all()
    
    videos = []
    for vr in video_restaurants:
        video = Video.query.get(vr.video_id)
        up_user = UpUser.query.filter_by(mid=video.up_mid).first()
        videos.append({
            'video': video,
            'up_user': up_user,
            'mention_count': vr.mention_count_in_video
        })
    
    feedbacks = UserFeedback.query.filter_by(
        restaurant_id=id
    ).order_by(UserFeedback.created_at.desc()).all()
    
    cross_platform_stats = CrossPlatformStats.query.filter_by(restaurant_id=id).first()
    
    active_alerts = ControversyAlert.query.filter_by(
        restaurant_id=id,
        is_active=True
    ).order_by(ControversyAlert.alert_level.desc()).all()
    
    xhs_posts = XiaohongshuPost.query.filter_by(restaurant_id=id).order_by(
        XiaohongshuPost.publish_time.desc()
    ).limit(10).all()
    
    dp_reviews = DianpingReview.query.filter_by(restaurant_id=id).order_by(
        DianpingReview.publish_time.desc()
    ).limit(10).all()
    
    return render_template('restaurant.html',
                         restaurant=restaurant,
                         videos=videos,
                         feedbacks=feedbacks,
                         cross_platform_stats=cross_platform_stats,
                         active_alerts=active_alerts,
                         has_active_alert=len(active_alerts) > 0,
                         xhs_posts=xhs_posts,
                         dp_reviews=dp_reviews)

@main_bp.route('/video/<bvid>')
def video_detail(bvid):
    video = Video.query.filter_by(bvid=bvid).first_or_404()
    up_user = UpUser.query.filter_by(mid=video.up_mid).first()
    
    video_restaurants = VideoRestaurant.query.filter_by(
        video_id=video.id
    ).join(Restaurant).order_by(VideoRestaurant.mention_count_in_video.desc()).all()
    
    restaurants = []
    for vr in video_restaurants:
        restaurant = Restaurant.query.get(vr.restaurant_id)
        restaurants.append({
            'restaurant': restaurant,
            'mention_count': vr.mention_count_in_video
        })
    
    return render_template('video.html',
                         video=video,
                         up_user=up_user,
                         restaurants=restaurants)

@main_bp.route('/feedback/<int:restaurant_id>', methods=['GET', 'POST'])
def add_feedback(restaurant_id):
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    
    if request.method == 'POST':
        user_name = request.form.get('user_name', '匿名用户')
        rating = float(request.form.get('rating', 0))
        content = request.form.get('content', '')
        avg_price_actual = request.form.get('avg_price_actual')
        
        feedback = UserFeedback(
            restaurant_id=restaurant_id,
            user_name=user_name,
            rating=rating,
            content=content,
            avg_price_actual=float(avg_price_actual) if avg_price_actual else None
        )
        db.session.add(feedback)
        db.session.commit()
        
        return redirect(url_for('main.restaurant_detail', id=restaurant_id))
    
    return render_template('feedback.html', restaurant=restaurant)

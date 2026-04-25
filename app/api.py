from flask import Blueprint, request, jsonify
from app.models import Restaurant, Video, UpUser, VideoRestaurant, UserFeedback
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

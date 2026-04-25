import math
from config import Config
from app.models import Restaurant, Video, VideoRestaurant, db

class HotScoreCalculator:
    def __init__(self):
        self.weights = Config.HOT_WEIGHTS
    
    def calculate_video_score(self, video):
        view_score = self._normalize_score(video.view_count, 'view')
        like_score = self._normalize_score(video.like_count, 'like')
        danmaku_score = self._normalize_score(video.danmaku_count, 'danmaku')
        comment_score = self._normalize_score(video.comment_count, 'comment')
        
        total_score = (
            view_score * self.weights['view_weight'] +
            like_score * self.weights['like_weight'] +
            danmaku_score * self.weights['danmaku_weight'] +
            comment_score * self.weights['comment_weight']
        )
        
        return total_score
    
    def _normalize_score(self, value, score_type):
        if value <= 0:
            return 0.0
        
        max_values = {
            'view': 10000000,
            'like': 1000000,
            'danmaku': 100000,
            'comment': 50000,
            'mention': 100
        }
        
        max_val = max_values.get(score_type, 100000)
        
        normalized = math.log1p(value) / math.log1p(max_val)
        
        return min(normalized, 1.0)
    
    def calculate_restaurant_score(self, restaurant):
        view_score = self._normalize_score(restaurant.total_view_count, 'view')
        like_score = self._normalize_score(restaurant.total_like_count, 'like')
        mention_score = self._normalize_score(restaurant.mention_count, 'mention')
        
        video_restaurants = VideoRestaurant.query.filter_by(
            restaurant_id=restaurant.id
        ).all()
        
        video_scores = []
        for vr in video_restaurants:
            video = Video.query.get(vr.video_id)
            if video:
                video_score = self.calculate_video_score(video)
                video_scores.append(video_score)
        
        avg_video_score = sum(video_scores) / len(video_scores) if video_scores else 0
        
        hot_score = (
            view_score * self.weights['view_weight'] +
            like_score * self.weights['like_weight'] +
            mention_score * self.weights['mention_weight'] +
            avg_video_score * 0.35
        )
        
        return round(hot_score, 4)
    
    def calculate_and_update_all_restaurants(self):
        restaurants = Restaurant.query.all()
        
        for restaurant in restaurants:
            self._update_restaurant_stats(restaurant)
            
            hot_score = self.calculate_restaurant_score(restaurant)
            restaurant.hot_score = hot_score
        
        db.session.commit()
        return len(restaurants)
    
    def _update_restaurant_stats(self, restaurant):
        video_restaurants = VideoRestaurant.query.filter_by(
            restaurant_id=restaurant.id
        ).all()
        
        total_view_count = 0
        total_like_count = 0
        total_mention_count = 0
        
        for vr in video_restaurants:
            video = Video.query.get(vr.video_id)
            if video:
                total_view_count += video.view_count
                total_like_count += video.like_count
                total_mention_count += vr.mention_count_in_video
        
        restaurant.total_view_count = total_view_count
        restaurant.total_like_count = total_like_count
        restaurant.mention_count = total_mention_count
    
    def get_top_restaurants(self, city=None, cuisine=None, limit=20):
        query = Restaurant.query
        
        if city:
            query = query.filter(Restaurant.city == city)
        if cuisine:
            query = query.filter(Restaurant.cuisine == cuisine)
        
        restaurants = query.order_by(Restaurant.hot_score.desc()).limit(limit).all()
        
        return [
            {
                **r.to_dict(),
                'rank': i + 1
            }
            for i, r in enumerate(restaurants)
        ]
    
    def calculate_video_restaurant_score(self, video_id, restaurant_id):
        video = Video.query.get(video_id)
        restaurant = Restaurant.query.get(restaurant_id)
        
        if not video or not restaurant:
            return None
        
        video_score = self.calculate_video_score(video)
        
        vr = VideoRestaurant.query.filter_by(
            video_id=video_id,
            restaurant_id=restaurant_id
        ).first()
        
        if vr:
            mention_score = self._normalize_score(vr.mention_count_in_video, 'mention')
            total_score = video_score * 0.7 + mention_score * 0.3
            return round(total_score, 4)
        
        return video_score

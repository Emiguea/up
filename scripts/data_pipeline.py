import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from crawler.bilibili_spider import BilibiliSpider
from nlp.entity_extractor import GeoEntityExtractor
from app import create_app, db
from app.models import UpUser, Video, Restaurant, VideoRestaurant, Danmaku, Comment

app = create_app('development')

class DataPipeline:
    def __init__(self):
        self.spider = BilibiliSpider()
        self.extractor = GeoEntityExtractor()
    
    def process_up_user(self, mid):
        up_info = self.spider.get_up_info(mid)
        if not up_info:
            return None
        
        existing_up = UpUser.query.filter_by(mid=mid).first()
        if existing_up:
            existing_up.name = up_info.get('name', existing_up.name)
            existing_up.avatar = up_info.get('face', existing_up.avatar)
            existing_up.signature = up_info.get('sign', existing_up.signature)
            existing_up.follower_count = up_info.get('fans', existing_up.follower_count)
            db.session.commit()
            return existing_up
        
        up_user = UpUser(
            mid=mid,
            name=up_info.get('name', ''),
            avatar=up_info.get('face', ''),
            signature=up_info.get('sign', ''),
            follower_count=up_info.get('fans', 0)
        )
        db.session.add(up_user)
        db.session.commit()
        return up_user
    
    def process_video(self, bvid, up_mid):
        video_info = self.spider.get_video_info(bvid)
        if not video_info:
            return None
        
        existing_video = Video.query.filter_by(bvid=bvid).first()
        if existing_video:
            return existing_video
        
        stat = self.spider.get_video_stat(bvid)
        
        video = Video(
            bvid=bvid,
            aid=video_info.get('aid'),
            up_mid=up_mid,
            title=video_info.get('title', ''),
            description=video_info.get('desc', ''),
            cover=video_info.get('pic', ''),
            duration=video_info.get('duration', 0),
            view_count=stat.get('view', 0) if stat else 0,
            like_count=stat.get('like', 0) if stat else 0,
            danmaku_count=stat.get('danmaku', 0) if stat else 0,
            comment_count=stat.get('reply', 0) if stat else 0,
            collect_count=stat.get('favorite', 0) if stat else 0,
            share_count=stat.get('share', 0) if stat else 0,
            publish_time=datetime.fromtimestamp(video_info.get('pubdate', 0)) if video_info.get('pubdate') else None
        )
        db.session.add(video)
        db.session.commit()
        
        return video
    
    def extract_restaurants_from_video(self, video):
        all_texts = []
        
        if video.title:
            all_texts.append(video.title)
        if video.description:
            all_texts.append(video.description)
        
        danmakus = Danmaku.query.filter_by(video_id=video.id).all()
        for danmaku in danmakus:
            all_texts.append(danmaku.content)
        
        comments = Comment.query.filter_by(video_id=video.id).all()
        for comment in comments:
            all_texts.append(comment.content)
        
        combined_text = ' '.join(all_texts)
        
        result = self.extractor.extract_all(combined_text)
        
        for restaurant_data in result['restaurants']:
            restaurant_name = restaurant_data['name']
            
            existing_restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
            
            if not existing_restaurant:
                city = result['cities'][0]['name'] if result['cities'] else None
                cuisine = result['cuisines'][0]['name'] if result['cuisines'] else None
                
                restaurant = Restaurant(
                    name=restaurant_name,
                    city=city,
                    cuisine=cuisine,
                    avg_price=result['price']['avg_price'],
                    price_range=result['price']['price_range']
                )
                db.session.add(restaurant)
                db.session.flush()
                restaurant_id = restaurant.id
            else:
                restaurant_id = existing_restaurant.id
            
            existing_vr = VideoRestaurant.query.filter_by(
                video_id=video.id,
                restaurant_id=restaurant_id
            ).first()
            
            if not existing_vr:
                vr = VideoRestaurant(
                    video_id=video.id,
                    restaurant_id=restaurant_id,
                    mention_count_in_video=1,
                    extracted_from=','.join(['title', 'description']),
                    confidence=restaurant_data.get('confidence', 0.7)
                )
                db.session.add(vr)
        
        db.session.commit()
    
    def process_danmakus(self, video, cid):
        danmakus = self.spider.get_danmaku(cid)
        
        for dm in danmakus:
            existing_dm = Danmaku.query.filter_by(
                video_id=video.id,
                content=dm['content'],
                send_time=dm['send_time']
            ).first()
            
            if not existing_dm:
                danmaku = Danmaku(
                    video_id=video.id,
                    content=dm['content'],
                    send_time=dm['send_time']
                )
                db.session.add(danmaku)
        
        db.session.commit()
    
    def process_comments(self, video, aid, max_pages=3):
        for page in range(1, max_pages + 1):
            comments = self.spider.get_comments(aid, page=page)
            
            for comment_data in comments:
                existing_comment = Comment.query.filter_by(
                    rpid=comment_data['rpid']
                ).first()
                
                if not existing_comment:
                    comment = Comment(
                        video_id=video.id,
                        rpid=comment_data['rpid'],
                        user_mid=comment_data.get('user_mid'),
                        user_name=comment_data.get('user_name'),
                        content=comment_data['content'],
                        like_count=comment_data.get('like_count', 0),
                        reply_count=comment_data.get('reply_count', 0),
                        publish_time=comment_data.get('publish_time')
                    )
                    db.session.add(comment)
            
            self.spider.delay(0.5)
        
        db.session.commit()
    
    def run_full_pipeline(self, mid_list=None, keyword='美食探店', limit=10):
        print('=== 开始数据采集流程 ===')
        
        if not mid_list:
            print(f'搜索关键词: {keyword}')
            videos = self.spider.search_food_videos(keyword=keyword, page=1, page_size=limit)
            
            mid_set = set()
            for video in videos:
                mid = video.get('mid')
                if mid:
                    mid_set.add(mid)
            
            mid_list = list(mid_set)[:limit]
        
        print(f'处理UP主数量: {len(mid_list)}')
        
        for mid in mid_list:
            print(f'\n处理UP主: {mid}')
            
            up_user = self.process_up_user(mid)
            if not up_user:
                print(f'  无法获取UP主信息，跳过')
                continue
            
            print(f'  UP主名称: {up_user.name}')
            
            videos = self.spider.get_up_videos(mid, page=1, page_size=10)
            
            for video_data in videos[:5]:
                bvid = video_data.get('bvid')
                if not bvid:
                    continue
                
                print(f'    处理视频: {bvid}')
                
                video = self.process_video(bvid, mid)
                if not video:
                    continue
                
                video_info = self.spider.get_video_info(bvid)
                if video_info:
                    cid = video_info.get('cid')
                    aid = video_info.get('aid')
                    
                    if cid:
                        self.process_danmakus(video, cid)
                    
                    if aid:
                        self.process_comments(video, aid, max_pages=2)
                
                self.extract_restaurants_from_video(video)
                
                self.spider.delay(1)
        
        print('\n=== 数据采集完成 ===')
    
    def update_hot_scores(self):
        from utils.hot_score import HotScoreCalculator
        calculator = HotScoreCalculator()
        count = calculator.calculate_and_update_all_restaurants()
        print(f'更新了 {count} 家餐厅的热度分数')

if __name__ == '__main__':
    with app.app_context():
        pipeline = DataPipeline()
        
        if len(sys.argv) > 1 and sys.argv[1] == 'update_scores':
            pipeline.update_hot_scores()
        else:
            sample_mids = [946974, 401742377, 391853962]
            pipeline.run_full_pipeline(mid_list=sample_mids, limit=3)
            pipeline.update_hot_scores()

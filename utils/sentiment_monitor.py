import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta, date
from typing import Dict, List, Optional
from collections import Counter
import json

from app import create_app, db
from app.models import (
    Restaurant, PlatformType,
    XiaohongshuPost, DianpingReview, Comment,
    SentimentAnalysis, PublicOpinionMonitor,
    ControversyAlert, CrossPlatformStats
)
from nlp.sentiment_analyzer import SentimentAnalyzer

app = create_app('development')

class PublicOpinionMonitorService:
    def __init__(self):
        self.analyzer = SentimentAnalyzer()
        
        self.controversy_config = {
            'negative_ratio_threshold': 0.3,
            'ratio_increase_threshold': 0.15,
            'critical_increase_threshold': 0.25,
            'min_reviews_for_alert': 10,
            'marketing_bubble_threshold': 0.6,
            'price_inconsistency_threshold': 0.3
        }
    
    def analyze_all_restaurant_reviews(self, restaurant_id: int) -> Dict:
        with app.app_context():
            restaurant = Restaurant.query.get(restaurant_id)
            if not restaurant:
                return {'error': 'Restaurant not found'}
            
            all_texts = []
            platform_texts = {
                'bilibili': [],
                'xiaohongshu': [],
                'dianping': []
            }
            
            bilibili_comments = Comment.query.filter(
                Comment.video_id.in_(
                    db.session.query(VideoRestaurant.video_id).filter(
                        VideoRestaurant.restaurant_id == restaurant_id
                    )
                )
            ).all()
            
            for comment in bilibili_comments:
                all_texts.append(comment.content)
                platform_texts['bilibili'].append(comment.content)
            
            xhs_posts = XiaohongshuPost.query.filter_by(restaurant_id=restaurant_id).all()
            for post in xhs_posts:
                text = f"{post.title or ''} {post.content or ''}"
                all_texts.append(text)
                platform_texts['xiaohongshu'].append(text)
            
            dp_reviews = DianpingReview.query.filter_by(restaurant_id=restaurant_id).all()
            for review in dp_reviews:
                all_texts.append(review.content)
                platform_texts['dianping'].append(review.content)
            
            overall_summary = self.analyzer.get_sentiment_summary(all_texts)
            
            platform_summaries = {}
            for platform, texts in platform_texts.items():
                if texts:
                    platform_summaries[platform] = self.analyzer.get_sentiment_summary(texts)
                else:
                    platform_summaries[platform] = None
            
            return {
                'restaurant_id': restaurant_id,
                'restaurant_name': restaurant.name,
                'overall': overall_summary,
                'by_platform': platform_summaries,
                'total_reviews': len(all_texts),
                'by_platform_counts': {
                    'bilibili': len(platform_texts['bilibili']),
                    'xiaohongshu': len(platform_texts['xiaohongshu']),
                    'dianping': len(platform_texts['dianping'])
                }
            }
    
    def get_historical_baseline(self, restaurant_id: int, days: int = 30) -> Dict:
        with app.app_context():
            end_date = date.today()
            start_date = end_date - timedelta(days=days)
            
            monitors = PublicOpinionMonitor.query.filter(
                PublicOpinionMonitor.restaurant_id == restaurant_id,
                PublicOpinionMonitor.monitor_date.between(start_date, end_date)
            ).all()
            
            if not monitors:
                return {
                    'historical_negative_ratio': 0.2,
                    'historical_positive_ratio': 0.5,
                    'historical_avg_sentiment': 0.6,
                    'baseline_days': 0,
                    'data_points': 0
                }
            
            total_negative = sum(m.negative_count for m in monitors)
            total_positive = sum(m.positive_count for m in monitors)
            total = sum(m.total_count for m in monitors)
            avg_sentiment = sum(m.avg_sentiment_score for m in monitors) / len(monitors)
            
            return {
                'historical_negative_ratio': total_negative / total if total > 0 else 0.2,
                'historical_positive_ratio': total_positive / total if total > 0 else 0.5,
                'historical_avg_sentiment': avg_sentiment,
                'baseline_days': days,
                'data_points': len(monitors)
            }
    
    def check_for_controversy(self, restaurant_id: int) -> Dict:
        with app.app_context():
            restaurant = Restaurant.query.get(restaurant_id)
            if not restaurant:
                return {'error': 'Restaurant not found', 'has_controversy': False}
            
            baseline = self.get_historical_baseline(restaurant_id, days=30)
            analysis = self.analyze_all_restaurant_reviews(restaurant_id)
            
            current_negative_ratio = analysis['overall']['negative_ratio'] if analysis['overall'] else 0
            ratio_change = current_negative_ratio - baseline['historical_negative_ratio']
            
            all_texts = self._get_all_review_texts(restaurant_id)
            
            controversy_detection = self.analyzer.detect_controversy_signals(
                all_texts,
                historical_negative_ratio=baseline['historical_negative_ratio'],
                threshold_ratio_increase=self.controversy_config['ratio_increase_threshold']
            )
            
            marketing_bubble_risk = self._assess_marketing_bubble(restaurant_id, analysis)
            
            price_inconsistency = self._check_price_consistency(restaurant_id)
            
            active_alerts = ControversyAlert.query.filter_by(
                restaurant_id=restaurant_id,
                is_active=True
            ).all()
            
            should_create_alert = False
            alert_type = None
            alert_level = 'low'
            alert_title = ''
            alert_description = ''
            
            if controversy_detection['has_controversy_signal']:
                should_create_alert = True
                alert_type = 'negative_surge'
                alert_level = controversy_detection['risk_level']
                alert_title = f'{restaurant.name} - 近期负面评价突增'
                alert_description = (
                    f'近期负面比例 {current_negative_ratio:.1%}，'
                    f'相比历史基线 {baseline["historical_negative_ratio"]:.1%} '
                    f'上升了 {ratio_change:.1%}。'
                )
            
            elif marketing_bubble_risk > self.controversy_config['marketing_bubble_threshold']:
                should_create_alert = True
                alert_type = 'fake_review'
                alert_level = 'medium' if marketing_bubble_risk > 0.75 else 'low'
                alert_title = f'{restaurant.name} - 疑似营销泡沫风险'
                alert_description = (
                    f'各平台评价差异较大，疑似存在营销注水。'
                    f'营销泡沫风险指数: {marketing_bubble_risk:.2f}'
                )
            
            elif price_inconsistency > self.controversy_config['price_inconsistency_threshold']:
                should_create_alert = True
                alert_type = 'price_inconsistency'
                alert_level = 'low'
                alert_title = f'{restaurant.name} - 价格信息不一致'
                alert_description = '不同平台或用户反馈的人均价格差异较大，请谨慎参考。'
            
            alert = None
            if should_create_alert:
                existing_similar = ControversyAlert.query.filter_by(
                    restaurant_id=restaurant_id,
                    alert_type=alert_type,
                    is_active=True
                ).first()
                
                if not existing_similar:
                    alert = ControversyAlert(
                        restaurant_id=restaurant_id,
                        alert_type=alert_type,
                        alert_level=alert_level,
                        alert_title=alert_title,
                        alert_description=alert_description,
                        platform='all' if analysis['total_reviews'] > 0 else 'unknown',
                        negative_ratio=current_negative_ratio,
                        negative_ratio_change=ratio_change,
                        negative_count=controversy_detection.get('negative_count', 0),
                        trigger_keywords=json.dumps(controversy_detection.get('trigger_keywords', []), ensure_ascii=False),
                        sample_reviews=json.dumps(controversy_detection.get('sample_texts', [])[:3], ensure_ascii=False),
                        start_date=date.today(),
                        is_active=True,
                        resolution_status='pending'
                    )
                    db.session.add(alert)
                    db.session.commit()
                    
                    self._update_cross_platform_stats(restaurant_id, analysis, marketing_bubble_risk, price_inconsistency)
            
            return {
                'restaurant_id': restaurant_id,
                'restaurant_name': restaurant.name,
                'has_controversy': should_create_alert or len(active_alerts) > 0,
                'active_alerts': [a.to_dict() for a in active_alerts],
                'new_alert': alert.to_dict() if alert else None,
                'controversy_detection': controversy_detection,
                'baseline': baseline,
                'marketing_bubble_risk': marketing_bubble_risk,
                'price_inconsistency': price_inconsistency,
                'analysis': analysis
            }
    
    def _get_all_review_texts(self, restaurant_id: int) -> List[str]:
        texts = []
        
        from app.models import VideoRestaurant
        
        video_ids = db.session.query(VideoRestaurant.video_id).filter(
            VideoRestaurant.restaurant_id == restaurant_id
        ).all()
        video_ids = [v[0] for v in video_ids]
        
        if video_ids:
            comments = Comment.query.filter(Comment.video_id.in_(video_ids)).all()
            for c in comments:
                texts.append(c.content)
        
        xhs_posts = XiaohongshuPost.query.filter_by(restaurant_id=restaurant_id).all()
        for post in xhs_posts:
            text = f"{post.title or ''} {post.content or ''}"
            texts.append(text)
        
        dp_reviews = DianpingReview.query.filter_by(restaurant_id=restaurant_id).all()
        for review in dp_reviews:
            texts.append(review.content)
        
        return texts
    
    def _assess_marketing_bubble(self, restaurant_id: int, analysis: Dict) -> float:
        platform_summaries = analysis.get('by_platform', {})
        
        scores = []
        
        xhs_summary = platform_summaries.get('xiaohongshu')
        dp_summary = platform_summaries.get('dianping')
        bilibili_summary = platform_summaries.get('bilibili')
        
        if xhs_summary and dp_summary:
            xhs_positive = xhs_summary.get('positive_ratio', 0.5)
            dp_positive = dp_summary.get('positive_ratio', 0.5)
            diff = abs(xhs_positive - dp_positive)
            scores.append(diff * 1.5)
        
        if xhs_summary and xhs_summary.get('positive_ratio', 0) > 0.8:
            scores.append(0.3)
        
        if xhs_summary:
            avg_sentiment = xhs_summary.get('avg_sentiment_score', 0.5)
            if avg_sentiment > 0.85:
                scores.append(0.2)
        
        if dp_summary and xhs_summary:
            dp_count = dp_summary.get('total_count', 0)
            xhs_count = xhs_summary.get('total_count', 0)
            if xhs_count > 0 and dp_count > 0:
                ratio = xhs_count / dp_count
                if ratio > 3:
                    scores.append(0.2)
        
        return min(sum(scores), 1.0) if scores else 0.0
    
    def _check_price_consistency(self, restaurant_id: int) -> float:
        restaurant = Restaurant.query.get(restaurant_id)
        if not restaurant:
            return 0.0
        
        prices = []
        
        if restaurant.avg_price:
            prices.append(restaurant.avg_price)
        
        dp_reviews = DianpingReview.query.filter_by(restaurant_id=restaurant_id).all()
        for review in dp_reviews:
            if review.avg_price:
                prices.append(review.avg_price)
        
        if len(prices) < 2:
            return 0.0
        
        avg_price = sum(prices) / len(prices)
        if avg_price == 0:
            return 0.0
        
        max_deviation = max(abs(p - avg_price) for p in prices)
        deviation_ratio = max_deviation / avg_price
        
        return min(deviation_ratio, 1.0)
    
    def _update_cross_platform_stats(self, restaurant_id: int, analysis: Dict,
                                       marketing_bubble_risk: float, price_inconsistency: float):
        stats = CrossPlatformStats.query.filter_by(restaurant_id=restaurant_id).first()
        
        if not stats:
            stats = CrossPlatformStats(restaurant_id=restaurant_id)
            db.session.add(stats)
        
        overall = analysis.get('overall', {})
        by_platform = analysis.get('by_platform', {})
        counts = analysis.get('by_platform_counts', {})
        
        stats.total_reviews_all = overall.get('total_count', 0)
        stats.total_positive_all = overall.get('positive_count', 0)
        stats.total_negative_all = overall.get('negative_count', 0)
        stats.total_neutral_all = overall.get('neutral_count', 0)
        stats.avg_sentiment_all = overall.get('avg_sentiment_score', 0.5)
        
        xhs = by_platform.get('xiaohongshu')
        if xhs:
            stats.xiaohongshu_post_count = counts.get('xiaohongshu', 0)
            stats.xiaohongshu_positive_ratio = xhs.get('positive_ratio', 0)
            stats.xiaohongshu_avg_sentiment = xhs.get('avg_sentiment_score', 0.5)
        
        dp = by_platform.get('dianping')
        if dp:
            stats.dianping_review_count = counts.get('dianping', 0)
            stats.dianping_positive_ratio = dp.get('positive_ratio', 0)
            stats.dianping_avg_sentiment = dp.get('avg_sentiment_score', 0.5)
            
            dp_reviews = DianpingReview.query.filter_by(restaurant_id=restaurant_id).all()
            if dp_reviews:
                avg_ratings = [r.rating for r in dp_reviews if r.rating]
                if avg_ratings:
                    stats.dianping_avg_rating = sum(avg_ratings) / len(avg_ratings)
        
        bilibili = by_platform.get('bilibili')
        if bilibili:
            stats.bilibili_review_count = counts.get('bilibili', 0)
            stats.bilibili_positive_ratio = bilibili.get('positive_ratio', 0)
            stats.bilibili_avg_sentiment = bilibili.get('avg_sentiment_score', 0.5)
        
        stats.marketing_bubble_risk = marketing_bubble_risk
        stats.price_consistency_score = 1.0 - price_inconsistency
        
        active_alert = ControversyAlert.query.filter_by(
            restaurant_id=restaurant_id,
            is_active=True
        ).first()
        
        if active_alert:
            stats.has_active_alert = True
            stats.active_alert_level = active_alert.alert_level
            stats.active_alert_type = active_alert.alert_type
        else:
            stats.has_active_alert = False
            stats.active_alert_level = None
            stats.active_alert_type = None
        
        db.session.commit()
    
    def run_daily_monitor(self, restaurant_ids: List[int] = None):
        with app.app_context():
            if not restaurant_ids:
                restaurants = Restaurant.query.all()
                restaurant_ids = [r.id for r in restaurants]
            
            results = []
            for rid in restaurant_ids:
                try:
                    result = self.check_for_controversy(rid)
                    results.append(result)
                    print(f'监控餐厅 {rid} 完成: 争议检测={result.get("has_controversy", False)}')
                except Exception as e:
                    print(f'监控餐厅 {rid} 失败: {e}')
            
            return results
    
    def create_daily_monitor_record(self, restaurant_id: int, platform: str):
        with app.app_context():
            today = date.today()
            
            existing = PublicOpinionMonitor.query.filter_by(
                restaurant_id=restaurant_id,
                monitor_date=today,
                platform=platform
            ).first()
            
            if existing:
                return existing
            
            analysis = self.analyze_all_restaurant_reviews(restaurant_id)
            overall = analysis.get('overall', {})
            
            monitor = PublicOpinionMonitor(
                restaurant_id=restaurant_id,
                monitor_date=today,
                platform=platform,
                total_count=overall.get('total_count', 0),
                positive_count=overall.get('positive_count', 0),
                negative_count=overall.get('negative_count', 0),
                neutral_count=overall.get('neutral_count', 0),
                positive_ratio=overall.get('positive_ratio', 0),
                negative_ratio=overall.get('negative_ratio', 0),
                neutral_ratio=overall.get('neutral_ratio', 0),
                avg_sentiment_score=overall.get('avg_sentiment_score', 0.5),
                hot_keywords=json.dumps([k['word'] for k in overall.get('top_positive_keywords', [])[:10]], ensure_ascii=False),
                negative_keywords=json.dumps([k['word'] for k in overall.get('top_negative_keywords', [])[:10]], ensure_ascii=False)
            )
            
            db.session.add(monitor)
            db.session.commit()
            
            return monitor
    
    def resolve_alert(self, alert_id: int, resolution_notes: str = ''):
        with app.app_context():
            alert = ControversyAlert.query.get(alert_id)
            if not alert:
                return {'error': 'Alert not found'}
            
            alert.is_active = False
            alert.end_date = date.today()
            alert.resolution_status = 'resolved'
            alert.resolution_notes = resolution_notes
            
            stats = CrossPlatformStats.query.filter_by(restaurant_id=alert.restaurant_id).first()
            if stats:
                other_alerts = ControversyAlert.query.filter_by(
                    restaurant_id=alert.restaurant_id,
                    is_active=True
                ).filter(ControversyAlert.id != alert_id).first()
                
                if not other_alerts:
                    stats.has_active_alert = False
                    stats.active_alert_level = None
                    stats.active_alert_type = None
            
            db.session.commit()
            
            return {'success': True, 'alert_id': alert_id}

if __name__ == '__main__':
    monitor = PublicOpinionMonitorService()
    
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == 'monitor':
            print('开始每日舆情监控...')
            results = monitor.run_daily_monitor()
            print(f'监控完成，共处理 {len(results)} 家餐厅')
        elif sys.argv[1] == 'check' and len(sys.argv) > 2:
            restaurant_id = int(sys.argv[2])
            result = monitor.check_for_controversy(restaurant_id)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print('使用方法:')
        print('  python sentiment_monitor.py monitor          - 运行所有餐厅的每日监控')
        print('  python sentiment_monitor.py check <id>     - 检查指定餐厅的争议状态')

import requests
import time
import re
import json
from datetime import datetime
from typing import List, Dict, Optional
from config import Config

class DianpingSpider:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.dianping.com/',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.base_url = 'https://www.dianping.com'
        self.m_base_url = 'https://m.dianping.com'
    
    def search_shops(self, keyword: str, city_id: int = 1, 
                     page: int = 1, page_size: int = 20) -> List[Dict]:
        search_url = f'{self.m_base_url}/shop/ajaxsearch'
        
        params = {
            'cityId': city_id,
            'keyword': keyword,
            'page': page,
            'pageSize': page_size,
            'sortId': 0,
            'cityName': self._get_city_name(city_id),
        }
        
        try:
            response = self.session.get(search_url, params=params, timeout=10)
            data = response.json()
            
            if data.get('code') == 200:
                shops = data.get('data', {}).get('list', [])
                return [self._parse_shop_item(shop) for shop in shops]
        except Exception as e:
            print(f'大众点评搜索失败: {e}')
        
        return []
    
    def _get_city_name(self, city_id: int) -> str:
        city_map = {
            1: '北京',
            10: '上海',
            20: '广州',
            30: '深圳',
            50: '杭州',
            60: '南京',
            70: '苏州',
            80: '成都',
            90: '武汉',
            100: '西安',
            110: '重庆',
            120: '天津',
            130: '长沙',
            140: '郑州',
        }
        return city_map.get(city_id, '北京')
    
    def _parse_shop_item(self, shop_data: Dict) -> Dict:
        return {
            'shop_id': shop_data.get('shopId', 0),
            'shop_name': shop_data.get('shopName', ''),
            'branch_name': shop_data.get('branchName', ''),
            'address': shop_data.get('address', ''),
            'city': shop_data.get('cityName', ''),
            'region_name': shop_data.get('regionName', ''),
            'category_name': shop_data.get('categoryName', ''),
            'rating': shop_data.get('shopPower', 0) / 10 if shop_data.get('shopPower') else 0,
            'review_count': shop_data.get('reviewCount', 0),
            'avg_price': shop_data.get('avgPrice', 0),
            'default_image': shop_data.get('defaultImage', ''),
            'latitude': shop_data.get('latitude', 0),
            'longitude': shop_data.get('longitude', 0),
            'phone': shop_data.get('phone', ''),
            'open_time': shop_data.get('openTime', ''),
            'tag_list': shop_data.get('tagList', []),
        }
    
    def get_shop_detail(self, shop_id: int) -> Optional[Dict]:
        detail_url = f'{self.m_base_url}/shop/{shop_id}'
        
        try:
            response = self.session.get(detail_url, timeout=10)
            shop_data = self._parse_shop_page(response.text)
            
            if shop_data:
                shop_data['shop_id'] = shop_id
                return shop_data
        except Exception as e:
            print(f'获取大众点评店铺详情失败: {e}')
        
        return None
    
    def _parse_shop_page(self, html_text: str) -> Dict:
        shop_data = {}
        
        name_pattern = r'data-shop-name="([^"]+)"'
        match = re.search(name_pattern, html_text)
        if match:
            shop_data['shop_name'] = match.group(1)
        
        rating_pattern = r'shopPower:(\d+\.?\d*)'
        match = re.search(rating_pattern, html_text)
        if match:
            shop_data['rating'] = float(match.group(1)) / 10
        
        avg_price_pattern = r'avgPrice:(\d+)'
        match = re.search(avg_price_pattern, html_text)
        if match:
            shop_data['avg_price'] = int(match.group(1))
        
        address_pattern = r'address:"([^"]+)"'
        match = re.search(address_pattern, html_text)
        if match:
            shop_data['address'] = match.group(1)
        
        phone_pattern = r'phone:"([^"]+)"'
        match = re.search(phone_pattern, html_text)
        if match:
            shop_data['phone'] = match.group(1)
        
        return shop_data
    
    def get_shop_reviews(self, shop_id: int, page: int = 1, 
                          page_size: int = 20) -> List[Dict]:
        reviews_url = f'{self.m_base_url}/review/ajaxreview'
        
        params = {
            'shopId': shop_id,
            'page': page,
            'pageSize': page_size,
            'sortType': 1,
        }
        
        try:
            response = self.session.get(reviews_url, params=params, timeout=10)
            data = response.json()
            
            if data.get('code') == 200:
                reviews = data.get('data', {}).get('reviews', [])
                return [self._parse_review_item(review) for review in reviews]
        except Exception as e:
            print(f'获取大众点评评论失败: {e}')
        
        return []
    
    def _parse_review_item(self, review_data: Dict) -> Dict:
        review_images = []
        if review_data.get('picList'):
            review_images = [pic.get('url', '') for pic in review_data['picList']]
        
        timestamp = review_data.get('addTime', 0)
        publish_time = datetime.fromtimestamp(timestamp/1000) if timestamp else None
        
        return {
            'review_id': review_data.get('reviewId', ''),
            'user_id': review_data.get('userId', ''),
            'user_name': review_data.get('userName', ''),
            'user_avatar': review_data.get('userHead', ''),
            'user_level': review_data.get('userLevelName', ''),
            'content': review_data.get('content', ''),
            'image_urls': review_images,
            'rating': review_data.get('star', 0) / 10 if review_data.get('star') else 0,
            'taste_rating': review_data.get('taste', 0) / 10 if review_data.get('taste') else 0,
            'environment_rating': review_data.get('environment', 0) / 10 if review_data.get('environment') else 0,
            'service_rating': review_data.get('service', 0) / 10 if review_data.get('service') else 0,
            'avg_price': review_data.get('avgPrice', 0),
            'like_count': review_data.get('praiseCount', 0),
            'reply_count': review_data.get('replyCount', 0),
            'publish_time': publish_time,
            'tags': review_data.get('tags', []),
        }
    
    def search_restaurant_reviews(self, restaurant_name: str, city: str = '',
                                    max_pages: int = 3) -> Dict:
        city_id = self._get_city_id_by_name(city)
        
        shops = self.search_shops(restaurant_name, city_id=city_id, page=1, page_size=10)
        
        matched_shops = []
        for shop in shops:
            if self._is_name_matched(shop['shop_name'], restaurant_name):
                matched_shops.append(shop)
        
        result = {
            'matched_shops': matched_shops,
            'reviews': []
        }
        
        if matched_shops:
            main_shop = matched_shops[0]
            
            for page in range(1, max_pages + 1):
                reviews = self.get_shop_reviews(main_shop['shop_id'], page=page)
                
                if not reviews:
                    break
                
                for review in reviews:
                    review['shop_id'] = main_shop['shop_id']
                    review['shop_name'] = main_shop['shop_name']
                    result['reviews'].append(review)
                
                self.delay(1)
        
        return result
    
    def _get_city_id_by_name(self, city_name: str) -> int:
        city_id_map = {
            '北京': 1,
            '上海': 10,
            '广州': 20,
            '深圳': 30,
            '杭州': 50,
            '南京': 60,
            '苏州': 70,
            '成都': 80,
            '武汉': 90,
            '西安': 100,
            '重庆': 110,
            '天津': 120,
            '长沙': 130,
            '郑州': 140,
        }
        return city_id_map.get(city_name, 1)
    
    def _is_name_matched(self, shop_name: str, restaurant_name: str) -> bool:
        shop_lower = shop_name.lower().replace(' ', '')
        rest_lower = restaurant_name.lower().replace(' ', '')
        
        if rest_lower in shop_lower:
            return True
        
        if len(restaurant_name) > 2:
            short_name = restaurant_name[:2].lower()
            if short_name in shop_lower and len(short_name) >= 2:
                return True
        
        return False
    
    def delay(self, seconds: float = 1.0):
        time.sleep(seconds)
    
    def set_cookies(self, cookies: Dict):
        self.session.cookies.update(cookies)

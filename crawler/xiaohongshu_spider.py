import requests
import time
import re
import json
from datetime import datetime
from typing import List, Dict, Optional
from config import Config

class XiaohongshuSpider:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.xiaohongshu.com/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.base_url = 'https://www.xiaohongshu.com'
        self.api_base = 'https://edith.xiaohongshu.com'
        
    def search_notes(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Dict]:
        search_url = f'{self.api_base}/api/sns/web/v1/search/notes'
        
        params = {
            'keyword': keyword,
            'page': page,
            'page_size': page_size,
            'search_id': '',
            'sort': 'general',
        }
        
        try:
            response = self.session.get(search_url, params=params, timeout=10)
            data = response.json()
            
            if data.get('code') == 0:
                notes = data.get('data', {}).get('items', [])
                return [self._parse_note_item(note) for note in notes]
        except Exception as e:
            print(f'小红书搜索失败: {e}')
        
        return []
    
    def _parse_note_item(self, note_data: Dict) -> Dict:
        note = note_data.get('note', {})
        
        return {
            'note_id': note.get('note_id', ''),
            'title': note.get('display_title', ''),
            'content': note.get('desc', ''),
            'user_id': note.get('user', {}).get('user_id', ''),
            'user_name': note.get('user', {}).get('nickname', ''),
            'user_avatar': note.get('user', {}).get('avatar', ''),
            'image_urls': [img.get('url', '') for img in note.get('image_list', [])],
            'like_count': note.get('interact_info', {}).get('liked_count', 0),
            'collect_count': note.get('interact_info', {}).get('collected_count', 0),
            'comment_count': note.get('interact_info', {}).get('comment_count', 0),
            'share_count': note.get('interact_info', {}).get('share_count', 0),
            'publish_time': None,
            'note_type': note.get('type', 'normal'),
        }
    
    def get_note_detail(self, note_id: str) -> Optional[Dict]:
        detail_url = f'{self.api_base}/api/sns/web/v1/feed'
        
        params = {
            'source_note_id': note_id,
            'image_formats': 'jpg,webp,avif'
        }
        
        try:
            response = self.session.get(detail_url, params=params, timeout=10)
            data = response.json()
            
            if data.get('code') == 0:
                items = data.get('data', {}).get('items', [])
                if items:
                    return self._parse_note_detail(items[0])
        except Exception as e:
            print(f'获取小红书笔记详情失败: {e}')
        
        return None
    
    def _parse_note_detail(self, item_data: Dict) -> Dict:
        note_card = item_data.get('note_card', {})
        
        timestamp = note_card.get('time', 0)
        publish_time = datetime.fromtimestamp(timestamp/1000) if timestamp else None
        
        return {
            'note_id': note_card.get('note_id', ''),
            'title': note_card.get('display_title', ''),
            'content': note_card.get('desc', ''),
            'user_id': note_card.get('user', {}).get('user_id', ''),
            'user_name': note_card.get('user', {}).get('nickname', ''),
            'user_avatar': note_card.get('user', {}).get('avatar', ''),
            'image_urls': [img.get('url_default', '') for img in note_card.get('image_list', [])],
            'like_count': note_card.get('interact_info', {}).get('liked_count', 0),
            'collect_count': note_card.get('interact_info', {}).get('collected_count', 0),
            'comment_count': note_card.get('interact_info', {}).get('comment_count', 0),
            'share_count': note_card.get('interact_info', {}).get('share_count', 0),
            'publish_time': publish_time,
            'tag_list': [tag.get('name', '') for tag in note_card.get('tag_list', [])],
            'at_user_list': [user.get('nickname', '') for user in note_card.get('at_user_list', [])],
        }
    
    def get_note_comments(self, note_id: str, cursor: str = '', num: int = 20) -> Dict:
        comments_url = f'{self.api_base}/api/sns/web/v2/comment/page'
        
        params = {
            'note_id': note_id,
            'cursor': cursor,
            'num': num,
            'top_comment_id': '',
            'image_formats': 'jpg,webp,avif'
        }
        
        try:
            response = self.session.get(comments_url, params=params, timeout=10)
            data = response.json()
            
            if data.get('code') == 0:
                comments_data = data.get('data', {})
                return {
                    'cursor': comments_data.get('cursor', ''),
                    'has_more': comments_data.get('has_more', False),
                    'comments': [self._parse_comment(c) for c in comments_data.get('comments', [])]
                }
        except Exception as e:
            print(f'获取小红书评论失败: {e}')
        
        return {'cursor': '', 'has_more': False, 'comments': []}
    
    def _parse_comment(self, comment_data: Dict) -> Dict:
        return {
            'comment_id': comment_data.get('id', ''),
            'content': comment_data.get('content', ''),
            'user_id': comment_data.get('user_info', {}).get('user_id', ''),
            'user_name': comment_data.get('user_info', {}).get('nickname', ''),
            'user_avatar': comment_data.get('user_info', {}).get('avatar', ''),
            'like_count': comment_data.get('like_count', 0),
            'create_time': datetime.fromtimestamp(comment_data.get('create_time', 0)) if comment_data.get('create_time') else None,
            'ip_location': comment_data.get('ip_location', ''),
            'sub_comments': [self._parse_comment(sub) for sub in comment_data.get('sub_comments', [])]
        }
    
    def search_restaurant_notes(self, restaurant_name: str, city: str = '', 
                                  max_pages: int = 3) -> List[Dict]:
        all_notes = []
        
        search_keyword = restaurant_name
        if city:
            search_keyword = f'{city} {restaurant_name}'
        
        for page in range(1, max_pages + 1):
            notes = self.search_notes(search_keyword, page=page)
            
            if not notes:
                break
            
            for note in notes:
                if self._is_restaurant_related(note, restaurant_name):
                    note_detail = self.get_note_detail(note['note_id'])
                    if note_detail:
                        all_notes.append(note_detail)
            
            self.delay(1)
        
        return all_notes
    
    def _is_restaurant_related(self, note: Dict, restaurant_name: str) -> bool:
        title = note.get('title', '').lower()
        content = note.get('content', '').lower()
        name_lower = restaurant_name.lower()
        
        if name_lower in title or name_lower in content:
            return True
        
        if len(restaurant_name) > 2:
            short_name = restaurant_name[:2]
            if short_name in title or short_name in content:
                return True
        
        return False
    
    def delay(self, seconds: float = 1.0):
        time.sleep(seconds)
    
    def set_cookies(self, cookies: Dict):
        self.session.cookies.update(cookies)

import requests
import time
import re
from datetime import datetime
from config import Config

class BilibiliSpider:
    def __init__(self):
        self.headers = Config.BILIBILI_HEADERS
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_up_info(self, mid):
        url = f'https://api.bilibili.com/x/space/acc/info?mid={mid}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                return data['data']
        except Exception as e:
            print(f'获取UP主信息失败: {e}')
        return None
    
    def get_up_videos(self, mid, page=1, page_size=30):
        url = f'https://api.bilibili.com/x/space/wbi/arc/search?mid={mid}&pn={page}&ps={page_size}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                return data['data']['list']['vlist']
        except Exception as e:
            print(f'获取UP主视频列表失败: {e}')
        return []
    
    def get_video_info(self, bvid):
        url = f'https://api.bilibili.com/x/web-interface/view?bvid={bvid}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                return data['data']
        except Exception as e:
            print(f'获取视频信息失败: {e}')
        return None
    
    def get_video_stat(self, bvid):
        url = f'https://api.bilibili.com/x/web-interface/stat?bvid={bvid}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                return data['data']
        except Exception as e:
            print(f'获取视频统计失败: {e}')
        return None
    
    def get_danmaku(self, cid):
        url = f'https://api.bilibili.com/x/v1/dm/list.so?oid={cid}'
        try:
            response = self.session.get(url)
            response.encoding = 'utf-8'
            return self._parse_danmaku_xml(response.text)
        except Exception as e:
            print(f'获取弹幕失败: {e}')
        return []
    
    def _parse_danmaku_xml(self, xml_text):
        danmakus = []
        pattern = r'<d p="([^"]+)">(.*?)</d>'
        matches = re.findall(pattern, xml_text)
        for match in matches:
            p_attrs = match[0].split(',')
            content = match[1]
            if len(p_attrs) >= 4:
                danmakus.append({
                    'content': content,
                    'send_time': float(p_attrs[0])
                })
        return danmakus
    
    def get_comments(self, aid, page=1, page_size=20):
        url = f'https://api.bilibili.com/x/v2/reply?type=1&oid={aid}&pn={page}&ps={page_size}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                replies = data['data'].get('replies', [])
                return [self._parse_comment(r) for r in replies]
        except Exception as e:
            print(f'获取评论失败: {e}')
        return []
    
    def _parse_comment(self, reply):
        return {
            'rpid': reply.get('rpid'),
            'user_mid': reply['member'].get('mid'),
            'user_name': reply['member'].get('uname'),
            'content': reply['content'].get('message'),
            'like_count': reply.get('like', 0),
            'reply_count': reply.get('rcount', 0),
            'publish_time': datetime.fromtimestamp(reply.get('ctime', 0))
        }
    
    def search_food_videos(self, keyword='美食探店', page=1, page_size=30):
        url = f'https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword={keyword}&page={page}&pagesize={page_size}'
        try:
            response = self.session.get(url)
            data = response.json()
            if data['code'] == 0:
                return data['data'].get('result', [])
        except Exception as e:
            print(f'搜索视频失败: {e}')
        return []
    
    def get_top_ups(self, keyword='美食', limit=100):
        ups = []
        videos = self.search_food_videos(keyword=keyword, page=1, page_size=50)
        
        mid_set = set()
        for video in videos:
            mid = video.get('mid')
            if mid and mid not in mid_set:
                mid_set.add(mid)
                up_info = self.get_up_info(mid)
                if up_info:
                    ups.append(up_info)
                    if len(ups) >= limit:
                        break
            time.sleep(0.5)
        
        return ups
    
    def delay(self, seconds=1):
        time.sleep(seconds)

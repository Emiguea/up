import re
import jieba
from collections import Counter
from typing import List, Dict, Tuple

class GeoEntityExtractor:
    def __init__(self):
        self.chinese_cities = self._load_chinese_cities()
        self.restaurant_patterns = [
            r'([^\s]{2,20}?(?:饭店|餐厅|酒家|酒楼|食府|菜馆|馆子|店|铺|楼|阁|轩|居|坊|馆))',
            r'([^\s]{2,20}?(?:火锅|烧烤|烤肉|烤鱼|炸鸡|汉堡|寿司|料理))',
            r'(老[^\s]{2,10}?)',
        ]
        self.price_patterns = [
            r'(?:人均|每人|一位|一个人)[\s\S]{0,10}?(\d+(?:\.\d+)?)\s*元',
            r'(\d+(?:\.\d+)?)\s*元[\s\S]{0,10}?(?:人均|每人|一位)',
        ]
        self.cuisine_keywords = {
            '川菜': ['川菜', '川味', '重庆', '成都', '麻辣', '火锅', '串串'],
            '粤菜': ['粤菜', '粤式', '广东', '广州', '潮汕', '早茶', '点心'],
            '湘菜': ['湘菜', '湘味', '湖南', '长沙', '剁椒'],
            '鲁菜': ['鲁菜', '鲁式', '山东', '济南'],
            '苏菜': ['苏菜', '苏式', '江苏', '苏州', '淮扬'],
            '浙菜': ['浙菜', '浙式', '浙江', '杭州'],
            '闽菜': ['闽菜', '闽式', '福建', '福州'],
            '徽菜': ['徽菜', '徽式', '安徽', '黄山'],
            '火锅': ['火锅', '涮锅', '串串香', '麻辣烫'],
            '烧烤': ['烧烤', '烤肉', '烤串', '撸串'],
            '日料': ['日料', '日式', '日本', '寿司', '刺身', '拉面'],
            '韩料': ['韩料', '韩式', '韩国', '烤肉', '泡菜'],
            '西餐': ['西餐', '西式', '牛排', '意面', '披萨'],
            '东南亚菜': ['东南亚', '泰式', '越南', '新加坡', '马来西亚'],
            '甜品': ['甜品', '蛋糕', '奶茶', '咖啡', '冰淇淋', '糖水']
        }
    
    def _load_chinese_cities(self) -> List[str]:
        return [
            '北京', '上海', '广州', '深圳', '杭州', '南京', '苏州', '成都',
            '武汉', '西安', '重庆', '天津', '长沙', '郑州', '东莞', '青岛',
            '合肥', '福州', '厦门', '济南', '宁波', '昆明', '大连', '沈阳',
            '哈尔滨', '长春', '石家庄', '太原', '南昌', '贵阳', '南宁', '海口',
            '乌鲁木齐', '兰州', '西宁', '银川', '呼和浩特', '拉萨',
            '无锡', '常州', '温州', '佛山', '珠海', '中山', '惠州', '烟台',
            '潍坊', '淄博', '泉州', '漳州', '金华', '嘉兴', '绍兴', '台州'
        ]
    
    def extract_restaurants(self, text: str) -> List[Dict]:
        restaurants = []
        
        for pattern in self.restaurant_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if len(match) >= 2 and len(match) <= 30:
                    restaurants.append({
                        'name': match,
                        'confidence': 0.7,
                        'source': 'pattern'
                    })
        
        words = jieba.lcut(text)
        for i, word in enumerate(words):
            if word in self.restaurant_patterns[0]:
                if i > 0:
                    name = words[i-1] + word
                    if len(name) >= 3:
                        restaurants.append({
                            'name': name,
                            'confidence': 0.6,
                            'source': 'jieba'
                        })
        
        return restaurants
    
    def extract_city(self, text: str) -> List[Dict]:
        cities = []
        for city in self.chinese_cities:
            if city in text:
                cities.append({
                    'name': city,
                    'confidence': 0.9,
                    'source': 'dictionary'
                })
        
        province_pattern = r'([^\s]{2,3}?(?:省|市))'
        matches = re.findall(province_pattern, text)
        for match in matches:
            if match not in [c['name'] for c in cities]:
                cities.append({
                    'name': match.replace('省', '').replace('市', ''),
                    'confidence': 0.7,
                    'source': 'pattern'
                })
        
        return cities
    
    def extract_address(self, text: str) -> List[Dict]:
        addresses = []
        
        address_pattern = r'[^\s]{2,10}?(?:路|街|道|巷|弄|号|楼|层|室|院|园|区|村)'
        matches = re.findall(address_pattern, text)
        for match in matches:
            if len(match) >= 3:
                addresses.append({
                    'address': match,
                    'confidence': 0.6,
                    'source': 'pattern'
                })
        
        return addresses
    
    def extract_price(self, text: str) -> Dict:
        prices = []
        for pattern in self.price_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                try:
                    price = float(match)
                    if 10 <= price <= 5000:
                        prices.append(price)
                except:
                    pass
        
        if prices:
            avg_price = sum(prices) / len(prices)
            price_range = self._get_price_range(avg_price)
            return {
                'avg_price': round(avg_price, 2),
                'price_range': price_range,
                'confidence': 0.7
            }
        
        return {
            'avg_price': None,
            'price_range': None,
            'confidence': 0.0
        }
    
    def _get_price_range(self, price: float) -> str:
        if price < 50:
            return '0-50'
        elif price < 100:
            return '50-100'
        elif price < 200:
            return '100-200'
        elif price < 500:
            return '200-500'
        else:
            return '500+'
    
    def extract_cuisine(self, text: str) -> List[Dict]:
        cuisines = []
        
        for cuisine, keywords in self.cuisine_keywords.items():
            count = 0
            for keyword in keywords:
                if keyword in text:
                    count += 1
            
            if count > 0:
                cuisines.append({
                    'name': cuisine,
                    'confidence': min(count * 0.2, 0.9),
                    'match_count': count
                })
        
        cuisines.sort(key=lambda x: x['confidence'], reverse=True)
        return cuisines
    
    def extract_all(self, text: str) -> Dict:
        return {
            'restaurants': self.extract_restaurants(text),
            'cities': self.extract_city(text),
            'addresses': self.extract_address(text),
            'price': self.extract_price(text),
            'cuisines': self.extract_cuisine(text)
        }
    
    def extract_from_multiple_texts(self, texts: List[str]) -> Dict:
        all_restaurants = Counter()
        all_cities = Counter()
        all_addresses = Counter()
        all_cuisines = Counter()
        all_prices = []
        
        for text in texts:
            result = self.extract_all(text)
            
            for r in result['restaurants']:
                all_restaurants[r['name']] += 1
            
            for c in result['cities']:
                all_cities[c['name']] += 1
            
            for a in result['addresses']:
                all_addresses[a['address']] += 1
            
            for cu in result['cuisines']:
                all_cuisines[cu['name']] += 1
            
            if result['price']['avg_price']:
                all_prices.append(result['price']['avg_price'])
        
        return {
            'restaurants': [{'name': k, 'count': v} for k, v in all_restaurants.most_common(10)],
            'cities': [{'name': k, 'count': v} for k, v in all_cities.most_common(5)],
            'addresses': [{'address': k, 'count': v} for k, v in all_addresses.most_common(5)],
            'cuisines': [{'name': k, 'count': v} for k, v in all_cuisines.most_common(5)],
            'avg_price': round(sum(all_prices) / len(all_prices), 2) if all_prices else None
        }

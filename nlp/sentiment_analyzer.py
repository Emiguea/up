import re
import json
import jieba
from typing import Dict, List, Tuple, Optional
from collections import Counter
from datetime import datetime

class SentimentAnalyzer:
    def __init__(self):
        self.positive_words = self._load_positive_words()
        self.negative_words = self._load_negative_words()
        self.negative_prefixes = self._load_negative_prefixes()
        self.degree_adverbs = self._load_degree_adverbs()
        self.service_negative = self._load_service_negative()
        self.price_negative = self._load_price_negative()
        self.food_negative = self._load_food_negative()
        self.environment_negative = self._load_environment_negative()
        
        self.service_positive = self._load_service_positive()
        self.price_positive = self._load_price_positive()
        self.food_positive = self._load_food_positive()
        self.environment_positive = self._load_environment_positive()
    
    def _load_positive_words(self) -> List[str]:
        return [
            '好吃', '美味', '棒', '赞', '不错', '好', '喜欢', '爱', '推荐', '超赞',
            '满意', '舒服', '新鲜', '嫩滑', '酥脆', '香', '甜', '鲜美', '浓郁', '正宗',
            '地道', '超值', '划算', '便宜', '实惠', '热情', '周到', '贴心', '耐心',
            '干净', '整洁', '舒服', '宽敞', '明亮', '安静', '雅致', '精美', '精致',
            '太棒了', '绝了', 'yyds', '天花板', '绝绝子', '神仙', '完美', '满分',
            '必点', '必吃', '首选', '第一', '最好', '最棒', '超级', '特别', '非常'
        ]
    
    def _load_negative_words(self) -> List[str]:
        return [
            '难吃', '不好吃', '差', '烂', '糟糕', '失望', '不喜欢', '讨厌', '坑',
            '贵', '不值', '坑人', '宰客', '贵得离谱', '性价比低',
            '慢', '等很久', '排队久', '慢死了', '半天不上',
            '差', '恶劣', '不耐烦', '冷漠', '不理人', '凶', '态度差',
            '脏', '不干净', '有异味', '蟑螂', '苍蝇', '头发', '虫子',
            '不新鲜', '臭', '酸', '坏了', '变质', '过期', '怪味',
            '咸', '淡', '没味', '太油', '太腻', '太辣', '太甜', '太硬', '太老',
            '失望透顶', '再也不来', '避雷', '踩雷', '避坑', '劝退', '不会再来',
            '虚假', '营销', '炒作', '名不副实', '言过其实', '网红店', '吹嘘'
        ]
    
    def _load_negative_prefixes(self) -> List[str]:
        return ['不', '没', '无', '非', '未', '别', '莫']
    
    def _load_degree_adverbs(self) -> Dict[str, float]:
        return {
            '非常': 1.5, '特别': 1.5, '超级': 1.5, '极其': 2.0, '相当': 1.2,
            '很': 1.3, '太': 1.3, '真': 1.2, '真的': 1.2, '确实': 1.2,
            '有点': 0.7, '稍微': 0.7, '比较': 0.8, '还算': 0.7, '勉强': 0.5,
            '最': 2.0, '极': 2.0, '无比': 2.0, '分外': 1.5, '格外': 1.5
        }
    
    def _load_service_negative(self) -> List[str]:
        return [
            '态度差', '服务差', '不理人', '冷漠', '不耐烦', '凶', '慢', '等',
            '排队', '催', '不理', '白眼', '投诉', '抱怨', '不满', '生气',
            '服务员', '服务生', '前台', '收银员', '接待', '领班', '经理'
        ]
    
    def _load_price_negative(self) -> List[str]:
        return [
            '贵', '不值', '坑', '宰', '性价比低', '不划算', '贵得离谱',
            '溢价', '涨价', '加价', '服务费', '茶位费', '强制消费',
            '人均', '单价', '价格', '费用', '账单', '买单', '结账'
        ]
    
    def _load_food_negative(self) -> List[str]:
        return [
            '难吃', '不新鲜', '臭', '酸', '坏', '变质', '过期', '怪味',
            '咸', '淡', '没味', '油', '腻', '辣', '甜', '硬', '老',
            '少', '量小', '不够', '偷工', '减料', '缩水', '分量',
            '食材', '原料', '配料', '调料', '酱料', '汤底', '锅底'
        ]
    
    def _load_environment_negative(self) -> List[str]:
        return [
            '脏', '乱', '差', '臭', '异味', '蟑螂', '苍蝇', '蚊子', '虫子', '头发',
            '小', '挤', '吵', '嘈杂', '热', '闷', '冷', '空调', '风扇',
            '位置', '座位', '桌子', '椅子', '装修', '装饰', '卫生', '干净'
        ]
    
    def _load_service_positive(self) -> List[str]:
        return ['热情', '周到', '贴心', '耐心', '主动', '微笑', '礼貌', '客气', '好', '棒', '赞']
    
    def _load_price_positive(self) -> List[str]:
        return ['便宜', '划算', '实惠', '超值', '性价比高', '不贵', '值', '优惠', '折扣', '活动']
    
    def _load_food_positive(self) -> List[str]:
        return ['好吃', '美味', '新鲜', '香', '棒', '赞', '嫩滑', '酥脆', '鲜美', '浓郁', '正宗', '地道']
    
    def _load_environment_positive(self) -> List[str]:
        return ['干净', '整洁', '舒服', '宽敞', '明亮', '安静', '雅致', '精美', '舒适', '好']
    
    def analyze(self, text: str) -> Dict:
        if not text or not text.strip():
            return {
                'sentiment_score': 0.5,
                'sentiment_label': 'neutral',
                'positive_words': [],
                'negative_words': [],
                'neutral_words': [],
                'confidence': 0.5,
                'aspects': {}
            }
        
        text_clean = self._clean_text(text)
        words = jieba.lcut(text_clean)
        
        positive_found = []
        negative_found = []
        neutral_found = []
        
        aspects = {
            'service': {'positive': [], 'negative': [], 'score': 0.5},
            'price': {'positive': [], 'negative': [], 'score': 0.5},
            'food': {'positive': [], 'negative': [], 'score': 0.5},
            'environment': {'positive': [], 'negative': [], 'score': 0.5}
        }
        
        i = 0
        while i < len(words):
            word = words[i]
            is_negative = False
            degree = 1.0
            
            if i > 0:
                prev_word = words[i-1]
                if prev_word in self.negative_prefixes:
                    is_negative = True
                if prev_word in self.degree_adverbs:
                    degree = self.degree_adverbs[prev_word]
            
            if word in self.positive_words:
                if is_negative:
                    negative_found.append({'word': words[i-1] + word, 'degree': degree})
                else:
                    positive_found.append({'word': word, 'degree': degree})
                
                self._classify_aspect(word, positive_found[-1] if not is_negative else negative_found[-1], aspects, is_negative)
            
            elif word in self.negative_words:
                if is_negative:
                    positive_found.append({'word': words[i-1] + word, 'degree': degree})
                else:
                    negative_found.append({'word': word, 'degree': degree})
                
                self._classify_aspect(word, negative_found[-1] if not is_negative else positive_found[-1], aspects, not is_negative)
            
            else:
                neutral_found.append(word)
            
            i += 1
        
        positive_score = sum(1.0 * item.get('degree', 1.0) for item in positive_found)
        negative_score = sum(1.0 * item.get('degree', 1.0) for item in negative_found)
        
        total_score = positive_score + negative_score
        
        if total_score == 0:
            sentiment_score = 0.5
            sentiment_label = 'neutral'
            confidence = 0.5
        else:
            sentiment_score = positive_score / total_score
            confidence = min(total_score / 5.0, 1.0)
            
            if sentiment_score >= 0.65:
                sentiment_label = 'positive'
            elif sentiment_score <= 0.35:
                sentiment_label = 'negative'
            else:
                sentiment_label = 'neutral'
        
        for aspect in aspects:
            pos_count = len(aspects[aspect]['positive'])
            neg_count = len(aspects[aspect]['negative'])
            total = pos_count + neg_count
            if total > 0:
                aspects[aspect]['score'] = pos_count / total
            else:
                aspects[aspect]['score'] = 0.5
        
        return {
            'sentiment_score': round(sentiment_score, 4),
            'sentiment_label': sentiment_label,
            'positive_words': [item['word'] for item in positive_found],
            'negative_words': [item['word'] for item in negative_found],
            'neutral_words': neutral_found[:20],
            'confidence': round(confidence, 4),
            'aspects': aspects,
            'positive_count': len(positive_found),
            'negative_count': len(negative_found)
        }
    
    def _classify_aspect(self, word: str, item: Dict, aspects: Dict, is_positive: bool):
        word_lower = word.lower()
        
        aspect_type = None
        
        for service_word in self.service_negative + self.service_positive:
            if service_word in word_lower:
                aspect_type = 'service'
                break
        
        if not aspect_type:
            for price_word in self.price_negative + self.price_positive:
                if price_word in word_lower:
                    aspect_type = 'price'
                    break
        
        if not aspect_type:
            for food_word in self.food_negative + self.food_positive:
                if food_word in word_lower:
                    aspect_type = 'food'
                    break
        
        if not aspect_type:
            for env_word in self.environment_negative + self.environment_positive:
                if env_word in word_lower:
                    aspect_type = 'environment'
                    break
        
        if aspect_type:
            if is_positive:
                aspects[aspect_type]['positive'].append(item['word'])
            else:
                aspects[aspect_type]['negative'].append(item['word'])
    
    def _clean_text(self, text: str) -> str:
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        return [self.analyze(text) for text in texts]
    
    def get_sentiment_summary(self, texts: List[str]) -> Dict:
        if not texts:
            return {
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
        
        results = self.analyze_batch(texts)
        
        positive_count = sum(1 for r in results if r['sentiment_label'] == 'positive')
        negative_count = sum(1 for r in results if r['sentiment_label'] == 'negative')
        neutral_count = sum(1 for r in results if r['sentiment_label'] == 'neutral')
        
        total = len(results)
        
        all_positive_words = []
        all_negative_words = []
        
        aspect_summary = {
            'service': {'positive': 0, 'negative': 0, 'total': 0, 'avg_score': 0.5},
            'price': {'positive': 0, 'negative': 0, 'total': 0, 'avg_score': 0.5},
            'food': {'positive': 0, 'negative': 0, 'total': 0, 'avg_score': 0.5},
            'environment': {'positive': 0, 'negative': 0, 'total': 0, 'avg_score': 0.5}
        }
        
        for r in results:
            all_positive_words.extend(r['positive_words'])
            all_negative_words.extend(r['negative_words'])
            
            for aspect in r['aspects']:
                aspect_data = r['aspects'][aspect]
                aspect_summary[aspect]['positive'] += len(aspect_data['positive'])
                aspect_summary[aspect]['negative'] += len(aspect_data['negative'])
                if aspect_data['score'] != 0.5:
                    aspect_summary[aspect]['total'] += 1
        
        for aspect in aspect_summary:
            pos = aspect_summary[aspect]['positive']
            neg = aspect_summary[aspect]['negative']
            total = pos + neg
            if total > 0:
                aspect_summary[aspect]['avg_score'] = pos / total
        
        avg_score = sum(r['sentiment_score'] for r in results) / total if total > 0 else 0.5
        
        pos_counter = Counter(all_positive_words)
        neg_counter = Counter(all_negative_words)
        
        return {
            'total_count': total,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'positive_ratio': round(positive_count / total, 4) if total > 0 else 0.0,
            'negative_ratio': round(negative_count / total, 4) if total > 0 else 0.0,
            'neutral_ratio': round(neutral_count / total, 4) if total > 0 else 0.0,
            'avg_sentiment_score': round(avg_score, 4),
            'top_positive_keywords': [{'word': w, 'count': c} for w, c in pos_counter.most_common(10)],
            'top_negative_keywords': [{'word': w, 'count': c} for w, c in neg_counter.most_common(10)],
            'aspect_summary': aspect_summary
        }
    
    def detect_controversy_signals(self, texts: List[str], 
                                      historical_negative_ratio: float = 0.2,
                                      threshold_ratio_increase: float = 0.15) -> Dict:
        if not texts:
            return {
                'has_controversy_signal': False,
                'current_negative_ratio': 0.0,
                'historical_negative_ratio': historical_negative_ratio,
                'ratio_change': 0.0,
                'trigger_keywords': [],
                'sample_texts': [],
                'risk_level': 'low'
            }
        
        summary = self.get_sentiment_summary(texts)
        
        current_negative_ratio = summary['negative_ratio']
        ratio_change = current_negative_ratio - historical_negative_ratio
        
        trigger_keywords = []
        for item in summary['top_negative_keywords']:
            word = item['word']
            for signal in ['营销', '炒作', '虚假', '名不副实', '避雷', '踩雷', '劝退', '再也不来']:
                if signal in word:
                    trigger_keywords.append(word)
                    break
        
        sample_texts = []
        results = self.analyze_batch(texts)
        for i, r in enumerate(results):
            if r['sentiment_label'] == 'negative' and len(sample_texts) < 5:
                sample_texts.append({
                    'text': texts[i][:200] + '...' if len(texts[i]) > 200 else texts[i],
                    'sentiment_score': r['sentiment_score'],
                    'negative_words': r['negative_words'][:5]
                })
        
        has_controversy = False
        risk_level = 'low'
        
        if ratio_change > threshold_ratio_increase or len(trigger_keywords) >= 2:
            has_controversy = True
            
            if ratio_change > 0.3 or len(trigger_keywords) >= 3:
                risk_level = 'critical'
            elif ratio_change > 0.2 or len(trigger_keywords) >= 2:
                risk_level = 'high'
            else:
                risk_level = 'medium'
        
        return {
            'has_controversy_signal': has_controversy,
            'current_negative_ratio': current_negative_ratio,
            'historical_negative_ratio': historical_negative_ratio,
            'ratio_change': round(ratio_change, 4),
            'trigger_keywords': trigger_keywords,
            'sample_texts': sample_texts,
            'risk_level': risk_level,
            'negative_count': summary['negative_count'],
            'total_count': summary['total_count']
        }

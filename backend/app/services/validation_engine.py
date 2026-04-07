import json
import os
from typing import Dict, List, Any
from config.config import settings

class ValidationEngine:
    def __init__(self):
        # 加载规则库和模板指纹库
        self.rules = self._load_rules()
        self.templates = self._load_templates()
    
    def _load_rules(self) -> Dict[str, Any]:
        """加载规则库"""
        # 优先从环境变量获取路径
        rules_path = os.environ.get('RULES_MASTER_PATH', settings.RULES_MASTER_PATH)
        if os.path.exists(rules_path):
            with open(rules_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _load_templates(self) -> Dict[str, Any]:
        """加载模板指纹库"""
        # 优先从环境变量获取路径
        templates_path = os.environ.get('TEMPLATE_FINGERPRINTS_PATH', settings.TEMPLATE_FINGERPRINTS_PATH)
        if os.path.exists(templates_path):
            with open(templates_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def identify_template(self, document_data: Dict[str, Any]) -> str:
        """识别文档类型
        
        Args:
            document_data: 文档数据
            
        Returns:
            模板ID
        """
        # 提取文档特征
        features = self._extract_features(document_data)
        
        # 匹配模板
        best_match = None
        highest_score = 0
        
        for template in self.templates.get('templates', []):
            score = self._calculate_match_score(template, features)
            if score > highest_score:
                highest_score = score
                best_match = template['id']
        
        return best_match or "Unknown"
    
    def _extract_features(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """提取文档特征
        
        Args:
            document_data: 文档数据
            
        Returns:
            文档特征
        """
        features = {
            "header_text": [],
            "title_keywords": [],
            "font_fingerprints": [],
            "ending_wording": [],
            "has_signer_line": False,
            "has_table": False
        }
        
        # 提取前10段文本
        for i, paragraph in enumerate(document_data.get('paragraphs', [])[:10]):
            text = paragraph.get('text', '').strip()
            if text:
                features["header_text"].append(text)
                
                # 提取标题关键词
                if i < 5:  # 前5段可能包含标题
                    for word in ["拜", "访", "函", "会", "议", "纪", "要", "请示", "报告"]:
                        if word in text:
                            features["title_keywords"].append(word)
                
                # 提取结尾用语
                if i > len(document_data.get('paragraphs', [])) - 5:  # 后5段可能包含结尾
                    for ending in ["以上，请示。", "以上，报告。"]:
                        if ending in text:
                            features["ending_wording"].append(ending)
                
                # 检查是否有签发人
                if "签发人" in text:
                    features["has_signer_line"] = True
            
            # 提取字体指纹
            for run in paragraph.get('runs', []):
                font_name = run.get('font_name') or run.get('east_asia_font')
                if font_name:
                    features["font_fingerprints"].append(font_name)
        
        # 检查是否有表格（简化版，实际需要解析表格）
        # 这里暂时返回False，实际实现需要解析文档中的表格
        features["has_table"] = False
        
        return features
    
    def _calculate_match_score(self, template: Dict[str, Any], features: Dict[str, Any]) -> int:
        """计算模板匹配得分
        
        Args:
            template: 模板信息
            features: 文档特征
            
        Returns:
            匹配得分
        """
        score = 0
        triggers = template.get('triggers', {})
        
        # 检查标题关键词
        if 'title_keywords' in triggers:
            for keyword in triggers['title_keywords']:
                if keyword in features['title_keywords']:
                    score += 2
        
        # 检查字体指纹
        if 'font_fingerprint' in triggers:
            if triggers['font_fingerprint'] in features['font_fingerprints']:
                score += 3
        
        # 检查结尾用语
        if 'ending_wording' in triggers:
            if triggers['ending_wording'] in features['ending_wording']:
                score += 2
        
        # 检查是否有签发人
        if 'has_signer_line' in triggers:
            if triggers['has_signer_line'] == features['has_signer_line']:
                score += 2
        
        # 检查是否有表格
        if 'has_table' in triggers:
            if triggers['has_table'] == features['has_table']:
                score += 2
        
        # 检查页眉文本
        if 'header_text' in triggers:
            for header in features['header_text']:
                if triggers['header_text'] in header:
                    score += 3
                    break
        
        # 检查排除关键词
        if 'exclude_keywords' in triggers:
            for keyword in triggers['exclude_keywords']:
                for header in features['header_text']:
                    if keyword in header:
                        score -= 2
                        break
        
        return score
    
    def validate_document(self, document_data: Dict[str, Any], template_id: str) -> List[Dict[str, Any]]:
        """验证文档格式
        
        Args:
            document_data: 文档数据
            template_id: 模板ID
            
        Returns:
            验证结果
        """
        results = []
        
        # 物理格式校验
        physical_results = self._validate_physical_format(document_data, template_id)
        results.extend(physical_results)
        
        # 语义校验
        semantic_results = self._validate_semantic_content(document_data, template_id)
        results.extend(semantic_results)
        
        return results
    
    def _validate_physical_format(self, document_data: Dict[str, Any], template_id: str) -> List[Dict[str, Any]]:
        """物理格式校验
        
        Args:
            document_data: 文档数据
            template_id: 模板ID
            
        Returns:
            校验结果
        """
        results = []
        
        # 校验页边距
        for section in document_data.get('sections', []):
            margins = self.rules.get('global_layout', {}).get('page_setup', {}).get('margins_cm', {})
            if margins:
                # 转换为英寸进行比较（1英寸 = 2.54厘米）
                left_margin_cm = section.get('left_margin', 0) * 2.54
                right_margin_cm = section.get('right_margin', 0) * 2.54
                top_margin_cm = section.get('top_margin', 0) * 2.54
                bottom_margin_cm = section.get('bottom_margin', 0) * 2.54
                
                if abs(left_margin_cm - margins.get('left', 0)) > 0.5:
                    results.append({
                        "tier": "RED",
                        "location": "Page Setup",
                        "issue": f"左边距错误，要求{ margins.get('left', 0) }cm，实际{ left_margin_cm:.1f }cm",
                        "suggestion": f"请将左边距设置为{ margins.get('left', 0) }cm"
                    })
                
                if abs(right_margin_cm - margins.get('right', 0)) > 0.5:
                    results.append({
                        "tier": "RED",
                        "location": "Page Setup",
                        "issue": f"右边距错误，要求{ margins.get('right', 0) }cm，实际{ right_margin_cm:.1f }cm",
                        "suggestion": f"请将右边距设置为{ margins.get('right', 0) }cm"
                    })
                
                if abs(top_margin_cm - margins.get('top', 0)) > 0.5:
                    results.append({
                        "tier": "RED",
                        "location": "Page Setup",
                        "issue": f"上边距错误，要求{ margins.get('top', 0) }cm，实际{ top_margin_cm:.1f }cm",
                        "suggestion": f"请将上边距设置为{ margins.get('top', 0) }cm"
                    })
                
                if abs(bottom_margin_cm - margins.get('bottom', 0)) > 0.5:
                    results.append({
                        "tier": "RED",
                        "location": "Page Setup",
                        "issue": f"下边距错误，要求{ margins.get('bottom', 0) }cm，实际{ bottom_margin_cm:.1f }cm",
                        "suggestion": f"请将下边距设置为{ margins.get('bottom', 0) }cm"
                    })
        
        # 校验字体
        fonts = self.rules.get('typography_fingerprints', {}).get('fonts', {})
        body_font = fonts.get('body', '仿宋_GB2312')
        
        for i, paragraph in enumerate(document_data.get('paragraphs', [])):
            for run in paragraph.get('runs', []):
                font_name = run.get('east_asia_font') or run.get('font_name')
                if font_name and font_name != body_font:
                    results.append({
                        "tier": "RED",
                        "location": f"Paragraph {i+1}",
                        "issue": f"字体错误，要求{ body_font }，实际{ font_name }",
                        "suggestion": f"请将字体设置为{ body_font }"
                    })
        
        return results
    
    def _validate_semantic_content(self, document_data: Dict[str, Any], template_id: str) -> List[Dict[str, Any]]:
        """语义内容校验
        
        Args:
            document_data: 文档数据
            template_id: 模板ID
            
        Returns:
            校验结果
        """
        results = []
        
        # 检查日期格式
        import re
        date_pattern = r'\d{4}年\d{1,2}月\d{1,2}日'
        
        for i, paragraph in enumerate(document_data.get('paragraphs', [])):
            text = paragraph.get('text', '')
            dates = re.findall(date_pattern, text)
            for date in dates:
                # 检查年份是否为当前年份
                import datetime
                current_year = str(datetime.datetime.now().year)
                if current_year not in date:
                    results.append({
                        "tier": "YELLOW",
                        "location": f"Paragraph {i+1}",
                        "issue": f"日期年份错误，当前年份为{ current_year }，文档中为{ date[:4] }",
                        "suggestion": "请使用当前年份"
                    })
        
        # 检查文种结束语
        ending_found = False
        for paragraph in document_data.get('paragraphs', [])[-5:]:  # 检查最后5段
            text = paragraph.get('text', '')
            if "以上，请示。" in text or "以上，报告。" in text:
                ending_found = True
                break
        
        if not ending_found:
            results.append({
                "tier": "YELLOW",
                "location": "Document Ending",
                "issue": "缺少文种结束语",
                "suggestion": "请在文档末尾添加合适的结束语，如'以上，请示。'或'以上，报告。'"
            })
        
        # 检查简称使用
        abbreviation_rules = self.rules.get('abbreviation_rules', {})
        for i, paragraph in enumerate(document_data.get('paragraphs', [])):
            text = paragraph.get('text', '')
            for full_name, abbreviation in abbreviation_rules.items():
                if full_name in text:
                    results.append({
                        "tier": "BLUE",
                        "location": f"Paragraph {i+1}",
                        "issue": f"使用了全称 '{full_name}'",
                        "suggestion": f"建议使用简称 '{abbreviation}'"
                    })
        
        # 检查常见错误
        prohibited_items = self.rules.get('prohibited_items_intercept', [])
        for i, paragraph in enumerate(document_data.get('paragraphs', [])):
            text = paragraph.get('text', '')
            for item in prohibited_items:
                if item in text:
                    results.append({
                        "tier": "RED",
                        "location": f"Paragraph {i+1}",
                        "issue": item,
                        "suggestion": "请修改此问题"
                    })
        
        # 检查表格格式
        # 这里简化处理，实际需要解析文档中的表格
        # 检查是否有表格相关的问题
        for i, paragraph in enumerate(document_data.get('paragraphs', [])):
            text = paragraph.get('text', '')
            if '表格' in text:
                # 检查表格字体
                for run in paragraph.get('runs', []):
                    font_name = run.get('east_asia_font') or run.get('font_name')
                    if font_name and font_name != '宋体':
                        results.append({
                            "tier": "YELLOW",
                            "location": f"Paragraph {i+1}",
                            "issue": "表格字体错误",
                            "suggestion": "表格应使用宋体"
                        })
        
        return results
    
    def generate_report(self, validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成检测报告
        
        Args:
            validation_results: 校验结果
            
        Returns:
            检测报告
        """
        report = {
            "results": validation_results,
            "summary": {
                "total": len(validation_results),
                "red": len([r for r in validation_results if r['tier'] == 'RED']),
                "yellow": len([r for r in validation_results if r['tier'] == 'YELLOW']),
                "blue": len([r for r in validation_results if r['tier'] == 'BLUE'])
            }
        }
        
        return report

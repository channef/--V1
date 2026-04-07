import docx
import json
from typing import Dict, List, Any

class DocumentParser:
    def __init__(self):
        pass
    
    def parse_document(self, file_path: str) -> Dict[str, Any]:
        """解析文档并返回结构化数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            包含文档结构和格式信息的字典
        """
        doc = docx.Document(file_path)
        
        document_data = {
            "paragraphs": [],
            "sections": [],
            "styles": {}
        }
        
        # 解析段落
        for i, paragraph in enumerate(doc.paragraphs):
            paragraph_data = self.extract_paragraph_info(paragraph, i)
            document_data["paragraphs"].append(paragraph_data)
        
        # 解析章节
        for i, section in enumerate(doc.sections):
            section_data = self.extract_section_info(section, i)
            document_data["sections"].append(section_data)
        
        # 解析样式
        document_data["styles"] = self.extract_styles(doc)
        
        return document_data
    
    def extract_paragraph_info(self, paragraph, index: int) -> Dict[str, Any]:
        """提取段落信息
        
        Args:
            paragraph: 段落对象
            index: 段落索引
            
        Returns:
            包含段落信息的字典
        """
        paragraph_data = {
            "index": index,
            "text": paragraph.text,
            "style_name": paragraph.style.name,
            "runs": [],
            "alignment": paragraph.alignment,
            "line_spacing": paragraph.paragraph_format.line_spacing,
            "space_before": paragraph.paragraph_format.space_before,
            "space_after": paragraph.paragraph_format.space_after,
            "first_line_indent": paragraph.paragraph_format.first_line_indent,
            "left_indent": paragraph.paragraph_format.left_indent,
            "right_indent": paragraph.paragraph_format.right_indent
        }
        
        # 提取run信息
        for j, run in enumerate(paragraph.runs):
            run_data = self.extract_run_info(run, j)
            paragraph_data["runs"].append(run_data)
        
        return paragraph_data
    
    def extract_run_info(self, run, index: int) -> Dict[str, Any]:
        """提取run信息
        
        Args:
            run: run对象
            index: run索引
            
        Returns:
            包含run信息的字典
        """
        run_data = {
            "index": index,
            "text": run.text,
            "font_name": run.font.name,
            "font_size": run.font.size.pt if run.font.size else None,
            "bold": run.bold,
            "italic": run.italic,
            "underline": run.underline,
            "color": run.font.color.rgb if run.font.color else None
        }
        
        # 尝试提取eastAsia字体信息（通过XML）
        try:
            from docx.oxml import parse_xml
            from docx.oxml.ns import nsdecls
            
            # 获取run的XML
            run_xml = run._r.xml
            if 'w:eastAsia' in run_xml:
                # 简单解析获取eastAsia字体
                import re
                match = re.search(r'w:eastAsia="([^"]+)"', run_xml)
                if match:
                    run_data["east_asia_font"] = match.group(1)
        except Exception:
            pass
        
        return run_data
    
    def extract_section_info(self, section, index: int) -> Dict[str, Any]:
        """提取章节信息
        
        Args:
            section: 章节对象
            index: 章节索引
            
        Returns:
            包含章节信息的字典
        """
        section_data = {
            "index": index,
            "page_width": section.page_width.inches,
            "page_height": section.page_height.inches,
            "left_margin": section.left_margin.inches,
            "right_margin": section.right_margin.inches,
            "top_margin": section.top_margin.inches,
            "bottom_margin": section.bottom_margin.inches,
            "header_distance": section.header_distance.inches,
            "footer_distance": section.footer_distance.inches,
            "orientation": section.orientation
        }
        
        return section_data
    
    def extract_styles(self, doc) -> Dict[str, Any]:
        """提取文档样式
        
        Args:
            doc: 文档对象
            
        Returns:
            包含样式信息的字典
        """
        styles = {}
        
        for style in doc.styles:
            if style.type == docx.enum.style.WD_STYLE_TYPE.PARAGRAPH:
                styles[style.name] = {
                    "type": "paragraph",
                    "font_name": style.font.name,
                    "font_size": style.font.size.pt if style.font.size else None,
                    "bold": style.font.bold,
                    "italic": style.font.italic,
                    "alignment": style.paragraph_format.alignment,
                    "line_spacing": style.paragraph_format.line_spacing,
                    "space_before": style.paragraph_format.space_before,
                    "space_after": style.paragraph_format.space_after
                }
            elif style.type == docx.enum.style.WD_STYLE_TYPE.CHARACTER:
                styles[style.name] = {
                    "type": "character",
                    "font_name": style.font.name,
                    "font_size": style.font.size.pt if style.font.size else None,
                    "bold": style.font.bold,
                    "italic": style.font.italic
                }
        
        return styles
    
    def extract_text_content(self, paragraph) -> str:
        """提取段落文本内容
        
        Args:
            paragraph: 段落对象
            
        Returns:
            段落文本
        """
        return paragraph.text
    
    def extract_format_info(self, paragraph) -> Dict[str, Any]:
        """提取段落格式信息
        
        Args:
            paragraph: 段落对象
            
        Returns:
            包含格式信息的字典
        """
        return {
            "alignment": paragraph.alignment,
            "line_spacing": paragraph.paragraph_format.line_spacing,
            "space_before": paragraph.paragraph_format.space_before,
            "space_after": paragraph.paragraph_format.space_after,
            "first_line_indent": paragraph.paragraph_format.first_line_indent,
            "left_indent": paragraph.paragraph_format.left_indent,
            "right_indent": paragraph.paragraph_format.right_indent
        }

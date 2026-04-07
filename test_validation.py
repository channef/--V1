import os
import sys

# 获取项目根目录
project_root = os.path.dirname(__file__)
# 添加backend目录到Python路径
sys.path.append(os.path.join(project_root, 'backend'))

# 修改环境变量，确保配置文件能够正确加载
os.environ['RULES_MASTER_PATH'] = os.path.join(project_root, 'backend', 'data', 'rules_master.json')
os.environ['TEMPLATE_FINGERPRINTS_PATH'] = os.path.join(project_root, 'backend', 'data', 'template_fingerprints.json')

from app.services.document_parser import DocumentParser
from app.services.validation_engine import ValidationEngine

# 测试文档路径
test_doc_path = os.path.join(project_root, '会议纪要.docx')

# 创建解析器和校验引擎
parser = DocumentParser()
validation_engine = ValidationEngine()

print(f"测试文档: {test_doc_path}")
print("=" * 50)

# 解析文档
try:
    document_data = parser.parse_document(test_doc_path)
    print(f"文档解析成功，共 {len(document_data.get('paragraphs', []))} 个段落")
    print("=" * 50)
    
    # 识别模板
    template_id = validation_engine.identify_template(document_data)
    print(f"识别模板: {template_id}")
    print("=" * 50)
    
    # 验证文档
    validation_results = validation_engine.validate_document(document_data, template_id)
    print(f"检测结果: 共 {len(validation_results)} 个问题")
    print("=" * 50)
    
    # 按级别分类
    red_issues = [r for r in validation_results if r['tier'] == 'RED']
    yellow_issues = [r for r in validation_results if r['tier'] == 'YELLOW']
    blue_issues = [r for r in validation_results if r['tier'] == 'BLUE']
    
    print(f"格式错误 (RED): {len(red_issues)}")
    for issue in red_issues:
        print(f"  - {issue['issue']} (位置: {issue['location']})")
    print()
    
    print(f"逻辑警告 (YELLOW): {len(yellow_issues)}")
    for issue in yellow_issues:
        print(f"  - {issue['issue']} (位置: {issue['location']})")
    print()
    
    print(f"优化建议 (BLUE): {len(blue_issues)}")
    for issue in blue_issues:
        print(f"  - {issue['issue']} (位置: {issue['location']})")
    print()
    
    # 生成报告
    report = validation_engine.generate_report(validation_results)
    print("报告摘要:")
    print(f"  总问题数: {report['summary']['total']}")
    print(f"  格式错误: {report['summary']['red']}")
    print(f"  逻辑警告: {report['summary']['yellow']}")
    print(f"  优化建议: {report['summary']['blue']}")
    
    print("\n测试完成！")
    
except Exception as e:
    print(f"测试失败: {str(e)}")

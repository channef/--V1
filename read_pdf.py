import PyPDF2

# 打开PDF文件
with open('公文管理工作经验分享（2025.12-1）.pdf', 'rb') as file:
    # 创建PDF读取器
    reader = PyPDF2.PdfReader(file)
    
    # 获取PDF页数
    num_pages = len(reader.pages)
    print(f"PDF文件共有 {num_pages} 页")
    
    # 读取每一页的内容
    for page_num in range(num_pages):
        print(f"\n第 {page_num + 1} 页:")
        page = reader.pages[page_num]
        text = page.extract_text()
        print(text)

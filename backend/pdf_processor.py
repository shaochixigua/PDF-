import PyPDF2
import pdfplumber

def extract_text_from_pdf(pdf_path):
    """从PDF文件中提取文本"""
    text = ''
    
    # 尝试使用 pdfplumber
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ''
        return text
    except Exception as e:
        # 回退到 PyPDF2
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    text += page.extract_text() or ''
            return text
        except Exception as e2:
            raise Exception(f"PDF提取失败: {str(e2)}")

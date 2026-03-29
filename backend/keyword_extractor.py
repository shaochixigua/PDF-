import jieba
import jieba.analyse
import requests
import json
import os
import re
from config import config as Config

def extract_keywords(text, top_k=10):
    """提取关键词"""
    # 如果配置了API Key，使用大模型提取关键词
    if Config.API_KEY:
        try:
            return extract_keywords_with_api(text, top_k)
        except Exception as e:
            print(f"API 调用失败，使用本地算法: {str(e)}")
            # 回退到本地算法
            return extract_keywords_local(text, top_k)
    else:
        # 使用本地算法
        return extract_keywords_local(text, top_k)

def extract_keywords_with_api(text, top_k=10):
    """使用大模型API提取关键词"""
    # 构建专业提示词
    system_prompt = """你是一位专业的文本分析专家。你的任务是从给定的文本中提取关键词，并为每个关键词提供详细的内容讲解。

【任务定义】
- 识别文本中最具代表性和重要性的关键词
- 为每个关键词提供专业的内容讲解，说明其在文本中的含义和重要性
- 按照重要性对关键词进行排序

【输出格式要求】
- 每个关键词独占一行
- 格式：关键词|权重|内容讲解
- 权重使用0.0-1.0之间的小数表示
- 内容讲解应简洁明了，50-100字为宜
- 仅输出关键词列表，不要添加任何标题、前缀或解释性文字

【内容范围界定】
- 关键词应涵盖文本的核心主题、重要概念、关键实体
- 优先选择具有实际意义的名词、动词和形容词
- 避免选择过于通用的词汇（如"进行"、"可以"等）

【语言规范】
- 必须使用标准简体中文输出
- 关键词和内容讲解都应为中文
- 语言风格应专业、准确、学术化

【质量标准】
- 相关性：关键词必须与文本内容高度相关
- 重要性：优先选择能够代表文本核心内容的词汇
- 多样性：关键词应覆盖文本的不同方面和主题
- 准确性：内容讲解应准确反映关键词在文本中的含义"""

    user_prompt = f"""请从以下文本中提取{top_k}个关键词，并为每个关键词提供内容讲解：

【原文内容】
{text[:3000]}

【输出要求】
- 提取{top_k}个关键词
- 格式：关键词|权重|内容讲解
- 权重范围：0.0-1.0
- 内容讲解：50-100字
- 语言：简体中文
- 仅输出关键词列表，不要其他内容

请直接输出："""

    # 构建API请求
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {Config.API_KEY}'
    }
    
    payload = {
        'model': Config.MODEL_NAME,
        'messages': [
            {
                'role': 'system',
                'content': system_prompt
            },
            {
                'role': 'user',
                'content': user_prompt
            }
        ],
        'max_tokens': 2000,
        'temperature': 0.5,
        'top_p': 0.9,
        'frequency_penalty': 0.3,
        'presence_penalty': 0.1
    }
    
    # 发送请求
    response = requests.post(
        Config.API_URL,
        headers=headers,
        data=json.dumps(payload),
        timeout=Config.API_TIMEOUT
    )
    
    # 处理响应
    if response.status_code == 200:
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # 解析返回的关键词
        keywords = parse_keywords_with_explanation(content, top_k)
        
        # 如果解析失败，回退到本地算法
        if not keywords:
            return extract_keywords_local(text, top_k)
        
        return keywords
    else:
        raise Exception(f"API 调用失败: {response.status_code} - {response.text}")

def parse_keywords_with_explanation(content, top_k):
    """解析带有内容讲解的关键词"""
    keywords = []
    lines = content.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 尝试解析格式：关键词|权重|内容讲解
        parts = line.split('|')
        if len(parts) >= 2:
            keyword = parts[0].strip()
            try:
                weight = float(parts[1].strip())
                explanation = parts[2].strip() if len(parts) > 2 else ""
                # 确保权重在合理范围内
                weight = max(0.0, min(1.0, weight))
                keywords.append((keyword, weight, explanation))
            except (ValueError, IndexError):
                continue
        elif len(parts) == 1 and line:
            # 尝试解析其他格式
            # 移除序号和标点
            line = re.sub(r'^\d+[\.、]\s*', '', line)
            if line and len(line) < 50:  # 假设关键词不会太长
                keywords.append((line, 0.5, ""))
    
    return keywords[:top_k]

def extract_keywords_local(text, top_k=10):
    """使用本地算法提取关键词"""
    # 设置停用词
    stopwords_path = os.path.join(os.path.dirname(__file__), 'stopwords.txt')
    jieba.analyse.set_stop_words(stopwords_path)
    
    # 提取关键词
    keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=True)
    
    # 添加空的内容讲解字段以保持格式一致
    return [(keyword, weight, "") for keyword, weight in keywords]

# 高亮关键词
def highlight_keywords(text, keywords):
    """在文本中高亮关键词"""
    highlighted_text = text
    for keyword_data in keywords:
        keyword = keyword_data[0] if isinstance(keyword_data, tuple) else keyword_data
        highlighted_text = highlighted_text.replace(keyword, f"<mark>{keyword}</mark>")
    return highlighted_text

# 获取关键词的内容讲解
def get_keyword_explanations(keywords):
    """获取关键词的内容讲解"""
    explanations = {}
    for keyword_data in keywords:
        if len(keyword_data) >= 3:
            keyword, weight, explanation = keyword_data[0], keyword_data[1], keyword_data[2]
            if explanation:
                explanations[keyword] = explanation
    return explanations

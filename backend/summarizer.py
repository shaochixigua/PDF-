import requests
import json
from config import config as Config

def generate_summary(text, ratio=0.3):
    """生成文本摘要"""
    # 如果配置了API Key，使用大模型生成摘要
    if Config.API_KEY:
        try:
            return generate_summary_with_api(text, ratio)
        except Exception as e:
            print(f"API 调用失败，使用本地算法: {str(e)}")
            # 回退到本地算法
            return generate_summary_local(text, ratio)
    else:
        # 使用本地算法
        return generate_summary_local(text, ratio)

def generate_summary_with_api(text, ratio=0.3):
    """使用大模型API生成摘要"""
    # 计算目标摘要长度
    target_length = int(len(text) * ratio)
    min_length = max(100, int(target_length * 0.5))
    max_length = min(2000, int(target_length * 1.5))
    
    # 构建专业提示词
    system_prompt = """你是一位专业的文本摘要专家。你的任务是对给定的文本生成高质量的中文摘要。

【任务定义】
- 准确提取原文的核心观点和关键信息
- 保持逻辑连贯性和语义完整性
- 使用简洁、专业的中文表达

【输出格式要求】
- 仅输出摘要内容，不要添加任何标题、前缀或解释性文字
- 摘要应为连贯的段落形式，避免分点罗列
- 字数控制在指定范围内

【内容范围界定】
- 聚焦原文的主旨和核心论点
- 包含重要的数据、结论和关键细节
- 忽略次要信息和重复内容

【语言规范】
- 必须使用标准简体中文输出
- 避免使用英文术语（除非原文专有名词）
- 语言风格应正式、客观、学术化

【质量标准】
- 准确性：忠实反映原文内容，不添加个人观点
- 完整性：涵盖原文的主要信息点
- 简洁性：去除冗余表达，保留核心内容
- 可读性：语句通顺，逻辑清晰"""

    user_prompt = f"""请对以下文本生成摘要：

【原文内容】
{text}

【摘要要求】
- 字数范围：{min_length}-{max_length}字
- 语言：简体中文
- 格式：连贯段落，不分点
- 风格：正式、客观、学术化

请直接输出摘要内容："""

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
        'max_tokens': max_length * 2,
        'temperature': 0.5,
        'top_p': 0.9,
        'frequency_penalty': 0.2,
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
        summary = result['choices'][0]['message']['content'].strip()
        # 清理可能的格式标记
        summary = clean_response(summary)
        return summary
    else:
        raise Exception(f"API 调用失败: {response.status_code} - {response.text}")

def generate_summary_local(text, ratio=0.3):
    """本地算法生成摘要"""
    # 简单实现：基于句子长度和位置权重
    sentences = text.split('。')
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # 计算句子权重（长度 + 位置）
    sentence_weights = []
    for i, sentence in enumerate(sentences):
        # 长度权重
        length_weight = len(sentence) / max(len(s) for s in sentences)
        # 位置权重（开头和结尾的句子更重要）
        position_weight = 1.0
        if i == 0 or i == len(sentences) - 1:
            position_weight = 1.5
        elif i == 1 or i == len(sentences) - 2:
            position_weight = 1.2
        
        total_weight = length_weight * position_weight
        sentence_weights.append((sentence, total_weight))
    
    # 排序并选择前 ratio 比例的句子
    sentence_weights.sort(key=lambda x: x[1], reverse=True)
    num_sentences = max(1, int(len(sentences) * ratio))
    top_sentences = [s[0] for s in sentence_weights[:num_sentences]]
    
    # 按原顺序排列
    top_sentence_set = set(top_sentences)
    summary = '。'.join([s for s in sentences if s in top_sentence_set]) + '。'
    
    return summary

def clean_response(text):
    """清理API响应中的格式标记"""
    # 移除常见的格式前缀
    prefixes = ['摘要：', '摘要:', '【摘要】', '总结：', '总结:', '【总结】']
    for prefix in prefixes:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()
    
    # 移除markdown代码块标记
    if text.startswith('```') and text.endswith('```'):
        lines = text.split('\n')
        if len(lines) > 2:
            text = '\n'.join(lines[1:-1]).strip()
    
    return text.strip()

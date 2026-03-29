import requests
import json
from config import config as Config

def analyze_content(text, keywords, summary):
    """分析内容并生成总结"""
    if Config.API_KEY:
        try:
            return analyze_content_with_api(text, keywords, summary)
        except Exception as e:
            print(f"API 调用失败: {str(e)}")
            return generate_local_analysis(text, keywords, summary)
    else:
        return generate_local_analysis(text, keywords, summary)

def analyze_content_with_api(text, keywords, summary):
    """使用大模型API生成内容分析和总结"""
    
    system_prompt = """你是一位专业的内容分析专家。你的任务是对给定的文本进行深度分析，生成全面、专业的总结报告。

【任务定义】
- 对文本内容进行系统性分析和总结
- 识别文本的核心观点、主要论据和关键结论
- 评估文本的价值和意义
- 提供结构化的总结报告

【输出格式要求】
- 使用Markdown格式输出
- 包含以下章节：
  1. 核心观点总结（200-300字）
  2. 主要内容梳理（分点列出，3-5点）
  3. 关键结论（分点列出，2-4点）
  4. 文本价值评估（100-150字）
- 每个章节使用清晰的标题

【内容范围界定】
- 核心观点：文本的中心思想和主要论点
- 主要内容：文本的各个部分及其相互关系
- 关键结论：文本得出的重要结论和建议
- 价值评估：文本的学术价值、实用价值或创新点

【语言规范】
- 必须使用标准简体中文输出
- 避免使用英文术语（除非原文专有名词）
- 语言风格应正式、客观、学术化
- 使用专业术语时应确保准确性

【质量标准】
- 准确性：忠实反映原文内容，不歪曲原意
- 全面性：涵盖文本的主要方面和重要信息
- 逻辑性：分析条理清晰，论证严密
- 深度性：不仅描述表面内容，还要揭示深层含义
- 实用性：总结应具有实际参考价值"""

    # 格式化关键词
    keyword_list = []
    for kw in keywords:
        if isinstance(kw, tuple) and len(kw) >= 2:
            keyword_list.append(f"{kw[0]}(权重:{kw[1]:.2f})")
        else:
            keyword_list.append(str(kw))
    
    user_prompt = f"""请对以下文本进行深度分析并生成总结报告：

【原文摘要】
{summary}

【关键词】
{', '.join(keyword_list)}

【原文内容】
{text[:4000]}

【输出要求】
- 语言：简体中文
- 格式：Markdown
- 包含核心观点总结、主要内容梳理、关键结论、文本价值评估四个章节
- 总字数：800-1200字

请生成专业的总结报告："""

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
        'max_tokens': 2500,
        'temperature': 0.6,
        'top_p': 0.9,
        'frequency_penalty': 0.2,
        'presence_penalty': 0.1
    }
    
    response = requests.post(
        Config.API_URL,
        headers=headers,
        data=json.dumps(payload),
        timeout=Config.API_TIMEOUT
    )
    
    if response.status_code == 200:
        result = response.json()
        analysis = result['choices'][0]['message']['content'].strip()
        return clean_analysis_response(analysis)
    else:
        raise Exception(f"API 调用失败: {response.status_code} - {response.text}")

def generate_local_analysis(text, keywords, summary):
    """生成本地分析总结"""
    keyword_list = [kw[0] if isinstance(kw, tuple) else str(kw) for kw in keywords[:5]]
    
    analysis = f"""## 核心观点总结

{summary[:300]}

## 主要内容梳理

1. **文本主题**：围绕{', '.join(keyword_list[:3])}等核心概念展开
2. **内容结构**：包含背景介绍、主体论述和结论总结
3. **关键信息**：涉及{len(keywords)}个重要关键词
4. **论述逻辑**：从问题提出到分析论证再到结论得出

## 关键结论

1. 文本核心观点明确，围绕主要关键词展开论述
2. 内容结构完整，逻辑清晰
3. 提供了有价值的学术或实用信息

## 文本价值评估

本文档是一篇结构完整的文章，涵盖了{', '.join(keyword_list)}等重要主题。文本内容具有一定的参考价值，可为相关领域的研究和实践提供支持。"""
    
    return analysis

def clean_analysis_response(text):
    """清理分析响应"""
    # 移除可能的格式前缀
    prefixes = ['总结报告', '分析报告', '内容分析', '以下是']
    for prefix in prefixes:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()
            if text.startswith('：') or text.startswith(':'):
                text = text[1:].strip()
    
    return text.strip()

def generate_section_summary(text, section_type='general'):
    """生成特定类型的总结"""
    if not Config.API_KEY:
        return "未配置API Key，无法生成总结"
    
    prompts = {
        'general': {
            'name': '综合总结',
            'system': '你是一位专业的文本总结专家，擅长生成全面、准确的文本总结。',
            'instruction': '请对以下文本生成综合总结，包含主要观点、关键信息和核心结论。'
        },
        'academic': {
            'name': '学术总结',
            'system': '你是一位学术写作专家，擅长分析学术文本并生成专业的学术总结。',
            'instruction': '请对以下学术文本生成总结，包含研究背景、方法、结果和结论。'
        },
        'business': {
            'name': '商业总结',
            'system': '你是一位商业分析专家，擅长从商业文档中提取关键信息。',
            'instruction': '请对以下商业文档生成总结，包含商业目标、策略、关键数据和建议。'
        },
        'technical': {
            'name': '技术总结',
            'system': '你是一位技术文档专家，擅长理解和总结技术内容。',
            'instruction': '请对以下技术文档生成总结，包含技术原理、实现方法、应用场景和注意事项。'
        }
    }
    
    prompt_info = prompts.get(section_type, prompts['general'])
    
    system_prompt = f"""{prompt_info['system']}

【任务定义】
- 准确提取文本的核心内容和关键信息
- 生成结构清晰、内容完整的总结
- 确保总结具有实际参考价值

【输出格式要求】
- 使用Markdown格式
- 包含标题和分点内容
- 语言简洁明了

【语言规范】
- 必须使用标准简体中文输出
- 语言风格应专业、客观

【质量标准】
- 准确性：忠实反映原文内容
- 完整性：涵盖主要信息点
- 可读性：语句通顺，逻辑清晰"""

    user_prompt = f"""{prompt_info['instruction']}

【文本内容】
{text[:3000]}

【输出要求】
- 语言：简体中文
- 格式：Markdown
- 字数：400-600字

请生成总结："""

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
        'max_tokens': 1500,
        'temperature': 0.6,
        'top_p': 0.9
    }
    
    response = requests.post(
        Config.API_URL,
        headers=headers,
        data=json.dumps(payload),
        timeout=Config.API_TIMEOUT
    )
    
    if response.status_code == 200:
        result = response.json()
        return result['choices'][0]['message']['content'].strip()
    else:
        raise Exception(f"API 调用失败: {response.status_code}")

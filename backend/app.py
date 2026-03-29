from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import requests
import json
import re
from pdf_processor import extract_text_from_pdf
from keyword_extractor import extract_keywords, highlight_keywords, get_keyword_explanations
from summarizer import generate_summary
from content_analyzer import analyze_content
from config import config as Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def make_api_request(payload, timeout=None):
    """统一的API请求函数，包含完整的错误处理"""
    if not timeout:
        timeout = Config.API_TIMEOUT
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {Config.API_KEY}',
        'Accept': 'application/json'
    }
    
    try:
        response = requests.post(
            Config.API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=timeout
        )
        
        # 检查HTTP状态码
        if response.status_code == 200:
            result = response.json()
            # 验证响应结构
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content'].strip()
            else:
                raise Exception(f"API响应格式异常: {result}")
        elif response.status_code == 401:
            raise Exception("API认证失败，请检查API Key是否正确")
        elif response.status_code == 429:
            raise Exception("API请求过于频繁，请稍后再试")
        elif response.status_code >= 500:
            raise Exception(f"API服务器错误: {response.status_code}")
        else:
            raise Exception(f"API调用失败: {response.status_code} - {response.text}")
            
    except requests.exceptions.Timeout:
        raise Exception(f"API请求超时（{timeout}秒），请检查网络连接或稍后重试")
    except requests.exceptions.ConnectionError:
        raise Exception("无法连接到API服务器，请检查网络连接")
    except requests.exceptions.RequestException as e:
        raise Exception(f"网络请求异常: {str(e)}")
    except json.JSONDecodeError:
        raise Exception("API响应解析失败，返回格式异常")

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        # 提取文本
        text = extract_text_from_pdf(filepath)
        
        # 提取关键词（现在包含内容讲解）
        keywords = extract_keywords(text, app.config['TOP_KEYWORDS'])
        
        # 高亮关键词
        highlighted_text = highlight_keywords(text, keywords)
        
        # 生成摘要
        summary = generate_summary(text, app.config['SUMMARY_RATIO'])
        
        # 生成内容分析和总结
        analysis = analyze_content(text, keywords, summary)
        
        # 获取关键词讲解
        keyword_explanations = get_keyword_explanations(keywords)
        
        return jsonify({
            'text': text,
            'keywords': keywords,
            'highlighted_text': highlighted_text,
            'summary': summary,
            'analysis': analysis,
            'keyword_explanations': keyword_explanations
        })
    else:
        return jsonify({'error': 'File type not allowed'}), 400

@app.route('/api/generate-ppt', methods=['POST'])
def generate_ppt():
    data = request.json
    if not data:
        return jsonify({'error': '缺少参数'}), 400
    
    keywords = data.get('keywords', [])
    summary = data.get('summary', '')
    text = data.get('text', '')
    title = data.get('title', '文档演示')
    
    # 检查 API Key 是否配置
    if not Config.API_KEY:
        return jsonify({'success': False, 'message': '请先配置大模型 API Key'}), 400
    
    try:
        # 构建专业的PPT生成提示词
        system_prompt = """你是一位专业的PPT设计专家和内容策划师。你的任务是根据给定的文档内容生成高质量的PPT演示文稿。

【任务定义】
- 分析文档内容，提取核心信息和关键观点
- 设计符合现代审美的PPT结构和布局
- 生成每个幻灯片的标题、内容和设计建议
- 确保PPT内容逻辑清晰、视觉美观

【输出格式要求】
- 使用Markdown格式输出
- 包含以下部分：
  1. PPT标题和副标题
  2. 目录页内容
  3. 每个幻灯片的详细内容（包括标题、要点、备注）
  4. 设计建议（配色方案、字体建议、布局建议）
- 每个幻灯片用"---"分隔

【内容范围界定】
- 封面页：标题、副标题、演讲者信息
- 目录页：主要内容概览
- 内容页：核心观点、关键数据、重要结论
- 总结页：要点回顾、结论、展望
- 结束页：感谢语、联系方式

【语言规范】
- 必须使用标准简体中文输出
- 标题简洁有力，内容精炼准确
- 避免长段落，使用要点形式
- 语言风格应专业、现代、有吸引力

【设计标准】
- 配色：建议使用协调的配色方案（如蓝色系、绿色系等）
- 字体：标题用粗体，正文清晰易读
- 布局：每页不超过5个要点，留白充足
- 视觉：建议使用图表、图标等视觉元素
- 一致性：整体风格统一，层次分明"""

        # 格式化关键词
        keyword_list = []
        for kw in keywords:
            if isinstance(kw, tuple) and len(kw) >= 1:
                keyword_list.append(kw[0])
            else:
                keyword_list.append(str(kw))
        
        user_prompt = f"""请根据以下文档内容生成一个专业的PPT演示文稿：

【PPT主题】
{title}

【关键词】
{', '.join(keyword_list[:10])}

【文档摘要】
{summary}

【原文内容】
{text[:3000]}

【输出要求】
- 生成8-12页幻灯片
- 语言：简体中文
- 格式：Markdown
- 包含封面、目录、内容页、总结页、结束页
- 每页提供设计建议和备注说明

请生成完整的PPT内容："""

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
            'max_tokens': 3000,
            'temperature': 0.7,
            'top_p': 0.9,
            'frequency_penalty': 0.2,
            'presence_penalty': 0.1
        }
        
        # 使用统一的API请求函数
        ppt_content = make_api_request(payload, timeout=60)
        
        return jsonify({
            'success': True,
            'message': 'PPT 生成成功',
            'content': ppt_content,
            'title': title
        })
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'生成失败: {str(e)}'}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """内容分析接口"""
    data = request.json
    if not data:
        return jsonify({'error': '缺少参数'}), 400
    
    text = data.get('text', '')
    keywords = data.get('keywords', [])
    summary = data.get('summary', '')
    analysis_type = data.get('type', 'general')
    
    if not Config.API_KEY:
        return jsonify({'error': '未配置API Key'}), 400
    
    try:
        from content_analyzer import generate_section_summary
        result = generate_section_summary(text, analysis_type)
        return jsonify({
            'success': True,
            'analysis': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'api_configured': bool(Config.API_KEY),
        'model': Config.MODEL_NAME if Config.API_KEY else None
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

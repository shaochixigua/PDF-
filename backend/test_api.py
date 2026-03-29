#!/usr/bin/env python3
"""
大模型API连通性测试脚本
"""
import requests
import json
from config import config as Config

def test_api_connection():
    """测试API连接"""
    print("=" * 60)
    print("大模型API连通性测试")
    print("=" * 60)
    
    # 检查配置
    print("\n【配置信息】")
    print(f"API URL: {Config.API_URL}")
    print(f"模型名称: {Config.MODEL_NAME}")
    print(f"API Key: {'已配置' if Config.API_KEY else '未配置'}")
    print(f"超时时间: {Config.API_TIMEOUT}秒")
    
    if not Config.API_KEY:
        print("\n❌ 错误: API Key未配置")
        return False
    
    # 构建测试请求
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {Config.API_KEY}',
        'Accept': 'application/json'
    }
    
    payload = {
        'model': Config.MODEL_NAME,
        'messages': [
            {
                'role': 'system',
                'content': '你是一个 helpful assistant。'
            },
            {
                'role': 'user',
                'content': '你好，请回复"API连接测试成功"，并简要说明你的功能。'
            }
        ],
        'max_tokens': 100,
        'temperature': 0.7
    }
    
    print("\n【发送测试请求】")
    print(f"请求URL: {Config.API_URL}")
    print(f"请求模型: {Config.MODEL_NAME}")
    
    try:
        response = requests.post(
            Config.API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=Config.API_TIMEOUT
        )
        
        print(f"\n【响应状态】")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应结构: 正常")
            
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print("\n【API响应内容】")
                print("-" * 60)
                print(content)
                print("-" * 60)
                print("\n✅ API连接测试成功！")
                
                # 检查是否为中文响应
                if any('\u4e00' <= char <= '\u9fff' for char in content):
                    print("✅ 响应内容为中文")
                else:
                    print("⚠️  响应内容非中文")
                
                return True
            else:
                print("\n❌ 错误: 响应结构异常")
                print(f"响应内容: {result}")
                return False
        else:
            print(f"\n❌ 错误: HTTP {response.status_code}")
            print(f"响应内容: {response.text}")
            
            # 提供错误说明
            if response.status_code == 401:
                print("\n💡 提示: API Key认证失败，请检查API Key是否正确")
            elif response.status_code == 404:
                print("\n💡 提示: API端点不存在，请检查URL配置")
            elif response.status_code == 429:
                print("\n💡 提示: 请求过于频繁，请稍后再试")
            elif response.status_code >= 500:
                print("\n💡 提示: 服务器错误，请检查API服务状态")
            
            return False
            
    except requests.exceptions.Timeout:
        print(f"\n❌ 错误: 请求超时（{Config.API_TIMEOUT}秒）")
        print("💡 提示: 请检查网络连接或增加超时时间")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ 错误: 连接失败")
        print(f"详细错误: {str(e)}")
        print("💡 提示: 请检查网络连接和API服务器状态")
        return False
    except requests.exceptions.RequestException as e:
        print(f"\n❌ 错误: 网络请求异常")
        print(f"详细错误: {str(e)}")
        return False
    except json.JSONDecodeError:
        print(f"\n❌ 错误: 响应解析失败")
        print("💡 提示: API返回格式异常")
        return False

def test_api_with_pdf_content():
    """使用PDF相关内容测试API"""
    print("\n" + "=" * 60)
    print("PDF处理功能测试")
    print("=" * 60)
    
    test_text = """
    人工智能（AI）是计算机科学的一个分支，致力于创造能够模拟人类智能的系统。
    机器学习是AI的核心技术之一，它使计算机能够从数据中学习并改进性能。
    深度学习是机器学习的一个子领域，使用神经网络来处理复杂的数据模式。
    """
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {Config.API_KEY}',
        'Accept': 'application/json'
    }
    
    # 测试摘要生成
    print("\n【测试摘要生成】")
    payload = {
        'model': Config.MODEL_NAME,
        'messages': [
            {
                'role': 'system',
                'content': '你是一个专业的文本摘要专家。请生成简洁的中文摘要。'
            },
            {
                'role': 'user',
                'content': f'请对以下文本生成摘要（100字以内）：\n\n{test_text}'
            }
        ],
        'max_tokens': 200,
        'temperature': 0.5
    }
    
    try:
        response = requests.post(
            Config.API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=Config.API_TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            summary = result['choices'][0]['message']['content']
            print("摘要生成成功:")
            print(f"  {summary}")
            print("✅ 摘要功能正常")
        else:
            print(f"❌ 摘要生成失败: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ 摘要生成异常: {str(e)}")
    
    # 测试关键词提取
    print("\n【测试关键词提取】")
    payload = {
        'model': Config.MODEL_NAME,
        'messages': [
            {
                'role': 'system',
                'content': '你是一个专业的关键词提取专家。请提取关键词并返回中文结果。'
            },
            {
                'role': 'user',
                'content': f'请从以下文本中提取3-5个关键词，格式为"关键词|权重|讲解"：\n\n{test_text}'
            }
        ],
        'max_tokens': 300,
        'temperature': 0.5
    }
    
    try:
        response = requests.post(
            Config.API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=Config.API_TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            keywords = result['choices'][0]['message']['content']
            print("关键词提取成功:")
            for line in keywords.split('\n')[:5]:
                if line.strip():
                    print(f"  {line.strip()}")
            print("✅ 关键词提取功能正常")
        else:
            print(f"❌ 关键词提取失败: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ 关键词提取异常: {str(e)}")

if __name__ == '__main__':
    # 运行连接测试
    success = test_api_connection()
    
    if success:
        # 如果连接成功，继续测试PDF功能
        test_api_with_pdf_content()
        
        print("\n" + "=" * 60)
        print("所有测试完成")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("测试中止：API连接失败")
        print("=" * 60)

#!/usr/bin/env python3
"""
测试不同模型名称，找出可用的模型
"""
import requests
import json
from config import config as Config

# 常见模型名称列表
model_names = [
    "claude-3-5-sonnet",
    "claude-3-5-sonnet-20240620",
    "claude-3-sonnet",
    "claude-3-opus",
    "claude-3-haiku",
    "gpt-4",
    "gpt-4o",
    "gpt-4o-mini",
    "gpt-3.5-turbo",
    "gpt-4-turbo",
    "claude-sonnet-4.5",
    "claude-sonnet-4-5"
]

def test_model(model_name):
    """测试单个模型"""
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {Config.API_KEY}',
        'Accept': 'application/json'
    }
    
    payload = {
        'model': model_name,
        'messages': [
            {
                'role': 'user',
                'content': '你好，请回复"测试
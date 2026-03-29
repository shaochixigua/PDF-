#!/usr/bin/env python3
"""
测试不同模型名称的可用性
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
    "
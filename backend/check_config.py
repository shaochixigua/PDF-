#!/usr/bin/env python3
"""
检查配置文件读取是否正确
"""
from config import config as Config

print("=" * 60)
print("配置文件检查")
print("=" * 60)

print(f"\nAPI URL: {Config.API_URL}")
print(f"API Key: {'已配置' if Config.API_KEY else '未配置'}")
print(f"模型名称: {Config.MODEL_NAME}")
print(f"超时时间: {Config.API_TIMEOUT}秒")

print("\n" + "=" * 60)
print("检查完成")
print("=" * 60)

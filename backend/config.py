import json
import os

class Config:
    def __init__(self):
        config_path = os.path.join(os.path.dirname(__file__), 'config.json')
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
    
    @property
    def UPLOAD_FOLDER(self):
        return self.config['upload']['folder']
    
    @property
    def ALLOWED_EXTENSIONS(self):
        return set(self.config['upload']['allowed_extensions'])
    
    @property
    def MAX_CONTENT_LENGTH(self):
        return self.config['upload']['max_content_length']
    
    @property
    def API_KEY(self):
        return self.config['api']['key']
    
    @property
    def API_URL(self):
        return self.config['api']['url']
    
    @property
    def MODEL_NAME(self):
        return self.config['api']['model_name']
    
    @property
    def API_TIMEOUT(self):
        return self.config['api']['timeout']
    
    @property
    def TOP_KEYWORDS(self):
        return self.config['keyword_extraction']['top_keywords']
    
    @property
    def SUMMARY_RATIO(self):
        return self.config['summary']['ratio']

# 创建全局配置实例
config = Config()

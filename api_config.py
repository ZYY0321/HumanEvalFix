#!/usr/bin/env python3
"""
API配置管理 - 管理各种商用模型API的配置
"""

import os
from typing import Dict, Any, Optional

class APIConfig:
    """API配置管理器"""
    
    def __init__(self):
        self.configs = {}
        self._load_default_configs()
    
    def _load_default_configs(self):
        """加载默认配置"""
        
        # OpenAI配置
        self.configs['openai'] = {
            'base_url': 'https://api.openai.com/v1',
            'models': {
                'gpt-3.5-turbo': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 30
                },
                'gpt-4': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 60
                },
                'gpt-4-turbo': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 60
                }
            }
        }
        
        # Anthropic Claude配置
        self.configs['anthropic'] = {
            'base_url': 'https://api.anthropic.com/v1',
            'models': {
                'claude-3-sonnet-20240229': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 30
                },
                'claude-3-opus-20240229': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 60
                }
            }
        }
        
        # 国内API服务配置示例
        self.configs['deepseek'] = {
            'base_url': 'https://api.deepseek.com/v1',
            'models': {
                'deepseek-coder': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 30
                }
            }
        }
        
        self.configs['zhipu'] = {
            'base_url': 'https://open.bigmodel.cn/api/paas/v4',
            'models': {
                'glm-4': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 30
                }
            }
        }
        
        # 自定义API配置（用于你的API密钥）
        self.configs['custom'] = {
            'base_url': 'https://api.apiyi.com/v1/responses',  # 你的自定义API地址
            'models': {
                'gpt-4o-mini': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 60
                },
                'gpt-3.5-turbo': {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'timeout': 30
                }
            }
        }
    
    def get_config(self, provider: str, model_name: str = None) -> Dict[str, Any]:
        """获取指定提供商和模型的配置"""
        if provider not in self.configs:
            raise ValueError(f"不支持的API提供商: {provider}")
        
        config = self.configs[provider].copy()
        
        if model_name and model_name in config['models']:
            # 合并模型特定配置
            model_config = config['models'][model_name]
            config.update(model_config)
        
        return config
    
    def add_custom_config(self, provider: str, base_url: str, models: Dict[str, Dict]):
        """添加自定义配置"""
        self.configs[provider] = {
            'base_url': base_url,
            'models': models
        }
    
    def list_providers(self) -> list:
        """列出所有支持的提供商"""
        return list(self.configs.keys())
    
    def list_models(self, provider: str) -> list:
        """列出指定提供商的所有模型"""
        if provider not in self.configs:
            return []
        return list(self.configs[provider]['models'].keys())

# 全局配置实例
api_config = APIConfig()

def get_api_key_from_env(provider: str = 'openai') -> Optional[str]:
    """从环境变量获取API密钥"""
    env_vars = {
        'openai': ['OPENAI_API_KEY', 'OPENAI_KEY'],
        'anthropic': ['ANTHROPIC_API_KEY', 'CLAUDE_API_KEY'],
        'deepseek': ['DEEPSEEK_API_KEY'],
        'zhipu': ['ZHIPU_API_KEY'],
        'custom': ['CUSTOM_API_KEY', 'API_KEY']
    }
    
    if provider in env_vars:
        for var in env_vars[provider]:
            key = os.getenv(var)
            if key:
                return key
    
    return None

def create_model_from_config(api_key: str, provider: str = 'custom', 
                           model_name: str = 'gpt-3.5-turbo') -> 'APICodeFixModel':
    """根据配置创建API模型实例"""
    from api_model import APICodeFixModel
    
    config = api_config.get_config(provider, model_name)
    
    return APICodeFixModel(
        api_key=api_key,
        model_name=model_name,
        base_url=config['base_url'],
        max_tokens=config.get('max_tokens', 1024),
        temperature=config.get('temperature', 0.1),
        timeout=config.get('timeout', 30)
    )

# 便捷函数：使用你的API密钥创建模型
def create_your_model(api_key: str = "sk-8t4sGAakvPVKfFLn9801056499284a66B31aC07b1f9907F3") -> 'APICodeFixModel':
    """使用你的API密钥创建模型实例"""
    return create_model_from_config(
        api_key=api_key,
        provider='custom',  # 使用自定义配置
        model_name='gpt-4o-mini'  # 使用你的模型
    )

if __name__ == "__main__":
    # 测试配置
    print("支持的API提供商:")
    for provider in api_config.list_providers():
        print(f"  {provider}: {api_config.list_models(provider)}")
    
    print(f"\n你的API密钥配置测试:")
    try:
        model = create_your_model()
        print(f"✅ 模型创建成功: {model.get_model_info()}")
    except Exception as e:
        print(f"❌ 模型创建失败: {e}")

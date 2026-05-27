"""
配置管理模块
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

DEFAULT_CONFIG = {
    "default_provider": "openai",
    "providers": {
        "openai": {
            "api_key": "",
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-4o-mini",
            "temperature": 0.7,
            "max_tokens": 4096,
        },
        "anthropic": {
            "api_key": "",
            "base_url": "https://api.anthropic.com",
            "model": "claude-3-sonnet-20240229",
            "temperature": 0.7,
            "max_tokens": 4096,
        },
        "gemini": {
            "api_key": "",
            "base_url": "https://generativelanguage.googleapis.com",
            "model": "gemini-pro",
            "temperature": 0.7,
            "max_tokens": 4096,
        },
        "glm": {
            "api_key": "",
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "model": "glm-4-flash",
            "temperature": 0.7,
            "max_tokens": 4096,
        },
    },
    "ui": {
        "theme": "monokai",
        "language": "zh",
        "show_line_numbers": True,
        "copy_to_clipboard": True,
    },
    "features": {
        "auto_save_history": True,
        "max_history": 100,
        "code_snippet_storage": "~/.codewhisper/snippets",
    }
}

class Config:
    """配置管理类"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".codewhisper"
        self.config_file = self.config_dir / "config.yaml"
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
                    # 合并默认配置
                    merged = DEFAULT_CONFIG.copy()
                    self._deep_update(merged, config)
                    return merged
            except Exception as e:
                print(f"⚠️  配置文件加载失败，使用默认配置: {e}")
                return DEFAULT_CONFIG.copy()
        return DEFAULT_CONFIG.copy()
    
    def _deep_update(self, base: Dict, update: Dict):
        """深度更新字典"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value
    
    def save(self):
        """保存配置到文件"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, allow_unicode=True, default_flow_style=False)
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        """设置配置项"""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    def get_provider_config(self, provider: Optional[str] = None) -> Dict[str, Any]:
        """获取提供商配置"""
        if provider is None:
            provider = self.get('default_provider', 'openai')
        return self.get(f'providers.{provider}', {})
    
    def set_api_key(self, provider: str, api_key: str):
        """设置API密钥"""
        self.set(f'providers.{provider}.api_key', api_key)
    
    @property
    def snippets_dir(self) -> Path:
        """获取代码片段存储目录"""
        path = self.get('features.code_snippet_storage', '~/.codewhisper/snippets')
        return Path(path).expanduser()
    
    @property
    def history_dir(self) -> Path:
        """获取历史记录目录"""
        return self.config_dir / "history"

# 全局配置实例
config = Config()
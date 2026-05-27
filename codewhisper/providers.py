"""
AI提供商管理模块
支持多AI模型统一接口
"""
import asyncio
from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, Any, Optional, List
import httpx
from openai import AsyncOpenAI


class BaseProvider(ABC):
    """AI提供商基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get('api_key', '')
        self.model = config.get('model', '')
        self.temperature = config.get('temperature', 0.7)
        self.max_tokens = config.get('max_tokens', 4096)
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], stream: bool = True) -> AsyncIterator[str]:
        """发送聊天请求"""
        pass
    
    @abstractmethod
    def validate_config(self) -> bool:
        """验证配置是否有效"""
        pass


class OpenAIProvider(BaseProvider):
    """OpenAI提供商"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = None
        if self.api_key:
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=config.get('base_url', 'https://api.openai.com/v1')
            )
    
    async def chat(self, messages: List[Dict[str, str]], stream: bool = True) -> AsyncIterator[str]:
        """流式聊天"""
        if not self.client:
            yield "\n❌ OpenAI API未配置"
            return
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=stream
            )

            if stream:
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            else:
                yield response.choices[0].message.content
        except Exception as e:
            yield f"\n❌ OpenAI API错误: {str(e)}"
    
    def validate_config(self) -> bool:
        return bool(self.api_key)


class AnthropicProvider(BaseProvider):
    """Anthropic Claude提供商"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = config.get('base_url', 'https://api.anthropic.com')
        self.headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
    
    async def chat(self, messages: List[Dict[str, str]], stream: bool = True) -> AsyncIterator[str]:
        """流式聊天"""
        try:
            # 转换消息格式
            system_msg = ""
            chat_messages = []
            for msg in messages:
                if msg.get('role') == 'system':
                    system_msg = msg.get('content', '')
                else:
                    chat_messages.append(msg)
            
            async with httpx.AsyncClient() as client:
                data = {
                    "model": self.model,
                    "messages": chat_messages,
                    "max_tokens": self.max_tokens,
                    "temperature": self.temperature,
                    "stream": stream
                }
                if system_msg:
                    data["system"] = system_msg
                
                if stream:
                    async with client.stream(
                        "POST",
                        f"{self.base_url}/v1/messages",
                        headers=self.headers,
                        json=data,
                        timeout=60.0
                    ) as response:
                        async for line in response.aiter_lines():
                            if line.startswith('data: '):
                                line = line[6:]
                                if line == '[DONE]':
                                    break
                                try:
                                    import json
                                    chunk = json.loads(line)
                                    if chunk.get('type') == 'content_block_delta':
                                        yield chunk.get('delta', {}).get('text', '')
                                except:
                                    pass
                else:
                    response = await client.post(
                        f"{self.base_url}/v1/messages",
                        headers=self.headers,
                        json=data,
                        timeout=60.0
                    )
                    result = response.json()
                    yield result.get('content', [{}])[0].get('text', '')
        except Exception as e:
            yield f"\n❌ Claude API错误: {str(e)}"
    
    def validate_config(self) -> bool:
        return bool(self.api_key)


class GeminiProvider(BaseProvider):
    """Google Gemini提供商"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = config.get('base_url', 'https://generativelanguage.googleapis.com')
    
    async def chat(self, messages: List[Dict[str, str]], stream: bool = True) -> AsyncIterator[str]:
        """流式聊天"""
        try:
            # 转换消息格式
            contents = []
            for msg in messages:
                role = "user" if msg.get('role') in ['user', 'system'] else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg.get('content', '')}]
                })
            
            async with httpx.AsyncClient() as client:
                url = f"{self.base_url}/v1beta/models/{self.model}:streamGenerateContent?key={self.api_key}"
                data = {
                    "contents": contents,
                    "generationConfig": {
                        "temperature": self.temperature,
                        "maxOutputTokens": self.max_tokens
                    }
                }
                
                async with client.stream(
                    "POST",
                    url,
                    json=data,
                    timeout=60.0
                ) as response:
                    async for line in response.aiter_lines():
                        if line.strip():
                            try:
                                import json
                                chunk = json.loads(line)
                                candidates = chunk.get('candidates', [])
                                if candidates:
                                    content = candidates[0].get('content', {})
                                    parts = content.get('parts', [])
                                    for part in parts:
                                        yield part.get('text', '')
                            except:
                                pass
        except Exception as e:
            yield f"\n❌ Gemini API错误: {str(e)}"
    
    def validate_config(self) -> bool:
        return bool(self.api_key)


class GLMProvider(BaseProvider):
    """智谱GLM提供商 (OpenAI兼容格式)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = None
        if self.api_key:
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=config.get('base_url', 'https://open.bigmodel.cn/api/paas/v4')
            )
    
    async def chat(self, messages: List[Dict[str, str]], stream: bool = True) -> AsyncIterator[str]:
        """流式聊天"""
        if not self.client:
            yield "\n❌ GLM API未配置"
            return
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=stream
            )

            if stream:
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            else:
                yield response.choices[0].message.content
        except Exception as e:
            yield f"\n❌ GLM API错误: {str(e)}"
    
    def validate_config(self) -> bool:
        return bool(self.api_key)


class ProviderManager:
    """提供商管理器"""
    
    PROVIDERS = {
        'openai': OpenAIProvider,
        'anthropic': AnthropicProvider,
        'gemini': GeminiProvider,
        'glm': GLMProvider,
    }
    
    @classmethod
    def get_provider(cls, name: str, config: Dict[str, Any]) -> Optional[BaseProvider]:
        """获取提供商实例"""
        provider_class = cls.PROVIDERS.get(name.lower())
        if provider_class:
            return provider_class(config)
        return None
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """列出所有支持的提供商"""
        return list(cls.PROVIDERS.keys())
    
    @classmethod
    def validate_provider(cls, name: str, config: Dict[str, Any]) -> bool:
        """验证提供商配置"""
        provider = cls.get_provider(name, config)
        if provider:
            return provider.validate_config()
        return False
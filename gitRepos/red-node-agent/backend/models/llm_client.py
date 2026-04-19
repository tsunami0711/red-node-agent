"""
LLM Client - 基于 Claude SDK 的模型调用封装
"""
import os
import json
import re
import logging
from typing import Literal
from dataclasses import dataclass
from anthropic import Anthropic

logger = logging.getLogger(__name__)

def parse_json_response_to_str(response: str) -> str:
    """解析 LLM 返回的 JSON 字符串，处理可能的 markdown 代码块"""
    json_str = re.sub(r'^```json\s*', '', response.strip())
    json_str = re.sub(r'^```\s*', '', json_str)
    json_str = re.sub(r'\s*```$', '', json_str)
    return json_str

def parse_json_response(response: str) -> dict:
    """解析 LLM 返回的 JSON 字符串，处理可能的 markdown 代码块"""
    json_str = re.sub(r'^```json\s*', '', response.strip())
    json_str = re.sub(r'^```\s*', '', json_str)
    json_str = re.sub(r'\s*```$', '', json_str)
    return json.loads(json_str)


@dataclass
class Message:
    """对话消息"""
    role: Literal["user", "assistant", "system"]
    content: str


@dataclass
class LLMResponse:
    """LLM 响应"""
    content: str
    raw_response: dict


class LLMClient:
    """LLM 客户端封装，基于 Anthropic Claude SDK"""

    def __init__(self):
        api_key = "sk-cp-2KLh0ISej_voJyqI-_W8Bo69NWratczySXCgBTjRfKCAZMjGMbnIU6lAXYnR7qwLF66TNC8FdzJlLGaekYdC480b5XB_hXaTQ511DWZ7M16AU5d-71nAFD4"
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is not set")

        self.client = None  # 延迟初始化
        self._api_key = api_key
        self.model = os.getenv("CLAUDE_MODEL", "MiniMax-M2.7")
        self.base_url = os.getenv("ANTHROPIC_BASE_URL", "https://api.minimaxi.com/anthropic")
        self._available = True
        logger.info(f"[LLMClient] Initialized with model: {self.model}")

    def _get_client(self):
        """延迟获取客户端（首次使用时初始化）"""
        if self.client is None:
            self.client = Anthropic(api_key=self._api_key, base_url=self.base_url)
        return self.client

    def chat(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """发送对话请求到 Claude"""
        logger.info(f"[LLMClient] Sending request with {len(messages)} messages, model: {self.model}")

        # 转换消息格式
        anthropic_messages = []
        for msg in messages:
            anthropic_messages.append({
                "role": msg.role,
                "content": msg.content
            })

        logger.debug(f"[LLMClient] Messages: {anthropic_messages}")

        try:
            client = self._get_client()
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=anthropic_messages
            )

            # 处理可能的多种 content block 类型 (TextBlock, ThinkingBlock 等)
            text_blocks = [block for block in response.content if hasattr(block, 'text')]
            content = text_blocks[0].text if text_blocks else ""
            raw_response = {
                "id": response.id,
                "model": response.model,
                "stop_reason": response.stop_reason,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }

            logger.info(f"[LLMClient] Received response: {content[:100]}...")
            logger.debug(f"[LLMClient] Raw response: {raw_response}")

            return LLMResponse(content=content, raw_response=raw_response)
        except Exception as e:
            logger.exception(f"[LLMClient] Error: {e}")
            raise

    def chat_simple(
        self,
        system: str | None,
        user_input: str,
        temperature: float = 0.7
    ) -> str:
        """简化的对话接口"""
        messages = [Message(role="user", content=user_input)]
        if system:
            # Claude SDK 使用独立的 system 参数
            return self.chat_with_system(system, messages, temperature)
        return self.chat(messages, temperature).content

    def chat_with_system(
        self,
        system_prompt: str,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """带 system prompt 的对话"""
        logger.info(f"[LLMClient] Chat with system prompt, {len(messages)} messages")

        anthropic_messages = []
        for msg in messages:
            anthropic_messages.append({
                "role": msg.role,
                "content": msg.content
            })

        try:
            client = self._get_client()
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=anthropic_messages
            )

            # 处理可能的多种 content block 类型 (TextBlock, ThinkingBlock 等)
            text_blocks = [block for block in response.content if hasattr(block, 'text')]
            content = text_blocks[0].text if text_blocks else ""
            logger.info(f"[LLMClient] request input: {str(anthropic_messages)[:100]}...")
            logger.info(f"[LLMClient] Received response: {content[:100]}...")
            return parse_json_response_to_str(content)
        except Exception as e:
            logger.exception(f"[LLMClient] Error: {e}")
            raise


# 全局单例
_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    """获取 LLM 客户端单例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def init_llm_client() -> bool:
    """初始化 LLM 客户端（启动时调用）"""
    global _llm_client
    try:
        _llm_client = LLMClient()
        logger.info("[LLMClient] LLM client initialized successfully")
        return True
    except ValueError as e:
        logger.warning(f"[LLMClient] LLM client not initialized: {e}")
        return False


def is_llm_available() -> bool:
    """检查 LLM 客户端是否可用"""
    global _llm_client
    if _llm_client is None:
        return False
    return _llm_client._available

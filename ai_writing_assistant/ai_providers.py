import os
import json
import httpx
from abc import ABC, abstractmethod

class AIProvider(ABC):
    @abstractmethod
    def generate(self, prompt, system_prompt="", max_tokens=2000, temperature=0.7):
        pass

    @abstractmethod
    def get_provider_name(self):
        pass

class OpenAIProvider(AIProvider):
    def __init__(self, api_key=None, model="gpt-3.5-turbo", base_url="https://api.openai.com/v1"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.base_url = base_url

    def get_provider_name(self):
        return "OpenAI"

    def generate(self, prompt, system_prompt="", max_tokens=2000, temperature=0.7):
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except httpx.HTTPError as e:
            raise Exception(f"OpenAI API request failed: {str(e)}")

class ClaudeProvider(AIProvider):
    def __init__(self, api_key=None, model="claude-3-sonnet-20240229"):
        self.api_key = api_key or os.getenv("CLAUDE_API_KEY")
        self.model = model

    def get_provider_name(self):
        return "Claude"

    def generate(self, prompt, system_prompt="", max_tokens=2000, temperature=0.7):
        if not self.api_key:
            raise ValueError("Claude API key not provided")

        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "user", "content": system_prompt + "\n\n" + prompt})
        else:
            messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result["content"][0]["text"]
        except httpx.HTTPError as e:
            raise Exception(f"Claude API request failed: {str(e)}")

class GeminiProvider(AIProvider):
    def __init__(self, api_key=None, model="gemini-pro"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model

    def get_provider_name(self):
        return "Google Gemini"

    def generate(self, prompt, system_prompt="", max_tokens=2000, temperature=0.7):
        if not self.api_key:
            raise ValueError("Gemini API key not provided")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

        contents = []
        if system_prompt:
            contents.append({"parts": [{"text": system_prompt + "\n\n" + prompt}]})
        else:
            contents.append({"parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": temperature
            }
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except httpx.HTTPError as e:
            raise Exception(f"Gemini API request failed: {str(e)}")

class MockProvider(AIProvider):
    def get_provider_name(self):
        return "Mock Provider"

    def generate(self, prompt, system_prompt="", max_tokens=2000, temperature=0.7):
        return f"[Mock Response] This is a simulated response for testing.\n\nPrompt was: {prompt[:100]}..."

class AIFactory:
    _providers = {}

    @classmethod
    def register_provider(cls, name, provider_class):
        cls._providers[name] = provider_class

    @classmethod
    def create_provider(cls, provider_type, **kwargs):
        if provider_type == "openai":
            return OpenAIProvider(**kwargs)
        elif provider_type == "claude":
            return ClaudeProvider(**kwargs)
        elif provider_type == "gemini":
            return GeminiProvider(**kwargs)
        elif provider_type == "mock":
            return MockProvider(**kwargs)
        else:
            raise ValueError(f"Unknown provider type: {provider_type}")

    @classmethod
    def get_available_providers(cls):
        return list(cls._providers.keys())

class WritingAssistant:
    def __init__(self, config):
        self.config = config
        self.provider = None
        self.init_provider()

    def init_provider(self):
        provider_type = self.config.default_provider
        if provider_type == "openai":
            self.provider = OpenAIProvider(
                api_key=self.config.openai_api_key,
                model=self.config.openai_model,
                base_url=self.config.openai_base_url
            )
        elif provider_type == "claude":
            self.provider = ClaudeProvider(
                api_key=self.config.claude_api_key,
                model=self.config.claude_model
            )
        elif provider_type == "gemini":
            self.provider = GeminiProvider(
                api_key=self.config.gemini_api_key,
                model=self.config.gemini_model
            )
        else:
            self.provider = MockProvider()

    def generate(self, prompt, system_prompt=None, max_tokens=None, temperature=None):
        if system_prompt is None:
            system_prompt = "你是一位专业的小说写作助手，擅长创作各种类型的小说，包括奇幻、科幻、言情、武侠等。你的文字流畅优美，情节生动感人，人物形象鲜明。"
        if max_tokens is None:
            max_tokens = self.config.max_tokens
        if temperature is None:
            temperature = self.config.temperature

        try:
            return self.provider.generate(prompt, system_prompt, max_tokens, temperature)
        except Exception as e:
            return f"生成失败: {str(e)}"

    def continue_writing(self, text, length=500):
        context = self.config.get_context_summary()
        prompt = f"""请续写以下小说内容，保持相同的风格和叙事节奏。

小说信息：
{context}

当前内容：
{text}

请续写约{length}字的内容，保持情节连贯性和人物性格一致性。"""

        return self.generate(prompt)

    def generate_dialogue(self, character1, character2, situation):
        context = self.config.get_context_summary()
        prompt = f"""请为以下两个角色生成一段对话。

小说信息：
{context}

角色1：{character1}
角色2：{character2}
情境：{situation}

请生成一段自然、符合角色性格的对话，大约200-500字。"""

        return self.generate(prompt)

    def optimize_scene(self, scene_text, style="生动"):
        context = self.config.get_context_summary()
        prompt = f"""请优化以下场景描写，使其更加{style}。

小说信息：
{context}

原始场景：
{scene_text}

请重写这个场景，增加细节描写和情感深度。"""

        return self.generate(prompt)

    def suggest_plot_development(self):
        context = self.config.get_context_summary()
        prompt = f"""基于当前的小说信息，提供3-5个可能的情节发展方向。

小说信息：
{context}

请分析当前的故事进度，提供几个有趣的、符合小说风格的发展方向。"""

        return self.generate(prompt)

    def polish_text(self, text, style="流畅"):
        context = self.config.get_context_summary()
        prompt = f"""请润色以下文字，使其更加{style}。

小说信息：
{context}

原始文字：
{text}

请修改病句、错别字，优化表达方式，但保持原作者的意图和风格。"""

        return self.generate(prompt)

    def generate_outline(self, num_chapters=10):
        context = self.config.get_context_summary()
        prompt = f"""请为这部小说生成一个{num_chapters}章的大纲。

小说信息：
{context}

请列出每一章的标题和主要情节内容。"""

        return self.generate(prompt)
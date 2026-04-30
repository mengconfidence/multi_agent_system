import os
import json

class Config:
    def __init__(self):
        self.project_name = "AI写作助手"
        self.version = "1.0.0"

        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

        self.claude_api_key = os.getenv("CLAUDE_API_KEY", "")
        self.claude_model = os.getenv("CLAUDE_MODEL", "claude-3-sonnet-20240229")

        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-pro")

        self.default_provider = "openai"
        self.temperature = 0.7
        self.max_tokens = 2000
        self.写作风格 = "流畅"
        self.小说类型 = "奇幻"

        self.novel_context = {
            "title": "",
            "genre": "",
            "style": "",
            "characters": [],
            "chapters": [],
            "current_chapter": 0
        }

        self.workspace_dir = "writing_workspace"
        self.auto_save_interval = 5

    def set_novel_info(self, title, genre, style):
        self.novel_context["title"] = title
        self.novel_context["genre"] = genre
        self.novel_context["style"] = style

    def add_character(self, name, description):
        self.novel_context["characters"].append({
            "name": name,
            "description": description
        })

    def add_chapter(self, chapter_num, title, content):
        self.novel_context["chapters"].append({
            "number": chapter_num,
            "title": title,
            "content": content
        })
        self.novel_context["current_chapter"] = chapter_num

    def get_context_summary(self):
        context = f"小说标题：{self.novel_context['title']}\n"
        context += f"类型：{self.novel_context['genre']}\n"
        context += f"风格：{self.novel_context['style']}\n\n"

        if self.novel_context["characters"]:
            context += "角色信息：\n"
            for char in self.novel_context["characters"]:
                context += f"- {char['name']}：{char['description']}\n"
            context += "\n"

        if len(self.novel_context["chapters"]) > 0:
            context += "已完成的章节：\n"
            for chapter in self.novel_context["chapters"][-3:]:
                content_preview = chapter['content'][:500] if len(chapter['content']) > 500 else chapter['content']
                context += f"第{chapter['number']}章 {chapter['title']}：\n{content_preview}...\n\n"

        return context

    def save_config(self, filepath):
        config_data = {
            "project_name": self.project_name,
            "version": self.version,
            "openai_model": self.openai_model,
            "default_provider": self.default_provider,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "novel_context": self.novel_context
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)

    def load_config(self, filepath):
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                config_data = json.load(f)
            self.project_name = config_data.get("project_name", self.project_name)
            self.version = config_data.get("version", self.version)
            self.openai_model = config_data.get("openai_model", self.openai_model)
            self.default_provider = config_data.get("default_provider", self.default_provider)
            self.temperature = config_data.get("temperature", self.temperature)
            self.max_tokens = config_data.get("max_tokens", self.max_tokens)
            self.novel_context = config_data.get("novel_context", self.novel_context)
            return True
        return False

    def ensure_workspace(self):
        if not os.path.exists(self.workspace_dir):
            os.makedirs(self.workspace_dir)
        return self.workspace_dir
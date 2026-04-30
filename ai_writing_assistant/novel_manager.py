import os
import json
import time
from datetime import datetime

class Novel:
    def __init__(self, title, genre, style):
        self.title = title
        self.genre = genre
        self.style = style
        self.characters = []
        self.chapters = []
        self.metadata = {
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "word_count": 0
        }

    def add_character(self, character):
        self.characters.append(character)
        self.update_metadata()

    def add_chapter(self, chapter):
        self.chapters.append(chapter)
        self.update_metadata()

    def update_metadata(self):
        self.metadata["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.metadata["word_count"] = self.calculate_word_count()

    def calculate_word_count(self):
        total = 0
        for chapter in self.chapters:
            total += len(chapter.get("content", ""))
        return total

    def to_dict(self):
        return {
            "title": self.title,
            "genre": self.genre,
            "style": self.style,
            "characters": self.characters,
            "chapters": self.chapters,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data):
        novel = cls(data["title"], data["genre"], data["style"])
        novel.characters = data.get("characters", [])
        novel.chapters = data.get("chapters", [])
        novel.metadata = data.get("metadata", {})
        return novel

class NovelManager:
    def __init__(self, workspace_dir="writing_workspace"):
        self.workspace_dir = workspace_dir
        self.current_novel = None
        self.ensure_workspace()

    def ensure_workspace(self):
        if not os.path.exists(self.workspace_dir):
            os.makedirs(self.workspace_dir)

    def create_novel(self, title, genre, style):
        self.current_novel = Novel(title, genre, style)
        return self.current_novel

    def load_novel(self, filepath):
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.current_novel = Novel.from_dict(data)
            return self.current_novel
        return None

    def save_novel(self, filepath=None):
        if self.current_novel is None:
            return False

        if filepath is None:
            filepath = os.path.join(self.workspace_dir, f"{self.current_novel.title}.json")

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.current_novel.to_dict(), f, ensure_ascii=False, indent=2)

        return True

    def export_to_text(self, output_path=None):
        if self.current_novel is None:
            return False

        if output_path is None:
            output_path = os.path.join(self.workspace_dir, f"{self.current_novel.title}.txt")

        content = []
        content.append(f"# {self.current_novel.title}\n")
        content.append(f"类型：{self.current_novel.genre}\n")
        content.append(f"风格：{self.current_novel.style}\n")
        content.append(f"字数：{self.current_novel.metadata['word_count']}\n\n")

        if self.current_novel.characters:
            content.append("## 角色介绍\n\n")
            for char in self.current_novel.characters:
                content.append(f"### {char.get('name', '未知')}\n")
                content.append(f"{char.get('description', '')}\n\n")

        content.append("---\n\n")

        for i, chapter in enumerate(self.current_novel.chapters):
            content.append(f"# {chapter.get('title', f'第{i+1}章')}\n\n")
            content.append(f"{chapter.get('content', '')}\n\n")
            content.append("---\n\n")

        with open(output_path, "w", encoding="utf-8") as f:
            f.writelines(content)

        return True

    def add_character(self, name, description):
        if self.current_novel:
            self.current_novel.add_character({
                "name": name,
                "description": description
            })
            return True
        return False

    def add_chapter(self, chapter_num, title, content):
        if self.current_novel:
            self.current_novel.add_chapter({
                "number": chapter_num,
                "title": title,
                "content": content
            })
            return True
        return False

    def get_novel_info(self):
        if self.current_novel:
            return {
                "title": self.current_novel.title,
                "genre": self.current_novel.genre,
                "style": self.current_novel.style,
                "chapters": len(self.current_novel.chapters),
                "characters": len(self.current_novel.characters),
                "word_count": self.current_novel.metadata.get("word_count", 0)
            }
        return None

class WritingSession:
    def __init__(self, assistant, manager):
        self.assistant = assistant
        self.manager = manager
        self.history = []

    def start_new_novel(self, title, genre, style):
        self.manager.create_novel(title, genre, style)
        self.history.append({
            "action": "create_novel",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"title": title, "genre": genre, "style": style}
        })

    def continue_chapter(self, current_text, length=500):
        result = self.assistant.continue_writing(current_text, length)
        self.history.append({
            "action": "continue_chapter",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"length": length}
        })
        return result

    def generate_dialogue(self, char1, char2, situation):
        result = self.assistant.generate_dialogue(char1, char2, situation)
        self.history.append({
            "action": "generate_dialogue",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"char1": char1, "char2": char2, "situation": situation}
        })
        return result

    def optimize_scene(self, scene_text, style="生动"):
        result = self.assistant.optimize_scene(scene_text, style)
        self.history.append({
            "action": "optimize_scene",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"style": style}
        })
        return result

    def suggest_plot(self):
        result = self.assistant.suggest_plot_development()
        self.history.append({
            "action": "suggest_plot",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        return result

    def polish_text(self, text, style="流畅"):
        result = self.assistant.polish_text(text, style)
        self.history.append({
            "action": "polish_text",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"style": style}
        })
        return result

    def generate_outline(self, num_chapters=10):
        result = self.assistant.generate_outline(num_chapters)
        self.history.append({
            "action": "generate_outline",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": {"num_chapters": num_chapters}
        })
        return result

    def save_session(self, filepath):
        session_data = {
            "history": self.history,
            "novel_info": self.manager.get_novel_info()
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

    def get_history(self):
        return self.history
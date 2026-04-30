import os
import sys
from config import Config
from ai_providers import WritingAssistant
from novel_manager import NovelManager, WritingSession

class WritingAssistantApp:
    def __init__(self):
        self.config = Config()
        self.assistant = None
        self.manager = None
        self.session = None

    def initialize(self):
        print("=" * 60)
        print("欢迎使用AI小说写作助手！")
        print("=" * 60)

        api_key = input("\n请输入OpenAI API密钥（或按回车使用环境变量）: ").strip()
        if api_key:
            self.config.openai_api_key = api_key

        if not self.config.openai_api_key:
            print("警告：未设置API密钥，将使用模拟模式")
            self.config.default_provider = "mock"

        self.assistant = WritingAssistant(self.config)
        self.manager = NovelManager(self.config.ensure_workspace())
        self.session = WritingSession(self.assistant, self.manager)

        print(f"\n✓ 初始化完成！当前使用 {self.assistant.provider.get_provider_name()}")

    def create_new_novel(self):
        print("\n" + "=" * 60)
        print("创建新小说")
        print("=" * 60)

        title = input("小说标题: ").strip() or "未命名小说"
        genre = input("小说类型（奇幻/科幻/言情/武侠等）: ").strip() or "奇幻"
        style = input("写作风格（流畅/华丽/朴实等）: ").strip() or "流畅"

        self.session.start_new_novel(title, genre, style)
        self.config.set_novel_info(title, genre, style)

        print(f"\n✓ 小说《{title}》创建成功！")

        if input("\n是否需要AI生成角色信息？(y/n): ").lower() == 'y':
            self.generate_characters()

        if input("\n是否需要AI生成大纲？(y/n): ").lower() == 'y':
            self.generate_outline()

    def generate_characters(self):
        num = int(input("生成几个主要角色？(1-5): ").strip() or "3")
        num = max(1, min(5, num))

        print(f"\n正在生成{num}个角色...")
        context = self.config.get_context_summary()
        prompt = f"""请为这部{self.config.novel_context['genre']}类型的小说生成{num}个主要角色。

小说信息：
{context}

请为每个角色提供：
- 姓名
- 年龄
- 外貌特征
- 性格特点
- 背景故事
- 在故事中的作用

请以清晰的格式输出。"""

        result = self.assistant.generate(prompt)
        print("\n" + "=" * 60)
        print("生成的角色")
        print("=" * 60)
        print(result)

        if input("\n是否将这些角色保存到小说中？(y/n): ").lower() == 'y':
            lines = result.split('\n')
            current_char = {}
            for line in lines:
                if line.strip():
                    if '姓名' in line or '名字' in line:
                        if current_char:
                            self.manager.add_character(current_char.get('name', ''), current_char.get('description', ''))
                        current_char = {'name': line.split('：')[-1].strip()}
                    elif '年龄' in line or '外貌' in line or '性格' in line or '背景' in line or '作用' in line:
                        current_char['description'] = current_char.get('description', '') + line + ' '
            if current_char:
                self.manager.add_character(current_char.get('name', ''), current_char.get('description', ''))
            print("✓ 角色已保存")

    def generate_outline(self):
        num = int(input("需要几章大纲？(1-20): ").strip() or "10")
        num = max(1, min(20, num))

        print(f"\n正在生成{num}章大纲...")
        result = self.session.generate_outline(num)

        print("\n" + "=" * 60)
        print("生成的大纲")
        print("=" * 60)
        print(result)

    def continue_writing(self):
        print("\n" + "=" * 60)
        print("章节续写")
        print("=" * 60)

        current_text = input("请输入当前章节内容（可直接粘贴）:\n").strip()

        if not current_text:
            print("内容不能为空")
            return

        length = int(input("希望续写多少字？(300-1000): ").strip() or "500")
        length = max(300, min(1000, length))

        print("\n正在续写...")
        result = self.session.continue_chapter(current_text, length)

        print("\n" + "=" * 60)
        print("续写结果")
        print("=" * 60)
        print(result)

        if input("\n是否保存这段内容到当前章节？(y/n): ").lower() == 'y':
            chapter_num = len(self.manager.current_novel.chapters) + 1
            title = input("章节标题: ").strip() or f"第{chapter_num}章"
            self.manager.add_chapter(chapter_num, title, current_text + "\n\n" + result)
            print("✓ 内容已保存")

    def generate_dialogue(self):
        print("\n" + "=" * 60)
        print("对话生成")
        print("=" * 60)

        char1 = input("角色1: ").strip()
        char2 = input("角色2: ").strip()
        situation = input("情境描述: ").strip() or "两人相遇，开始交谈"

        if not char1 or not char2:
            print("角色名不能为空")
            return

        print("\n正在生成对话...")
        result = self.session.generate_dialogue(char1, char2, situation)

        print("\n" + "=" * 60)
        print("生成的对话")
        print("=" * 60)
        print(result)

    def optimize_scene(self):
        print("\n" + "=" * 60)
        print("场景优化")
        print("=" * 60)

        scene = input("请输入需要优化的场景描写:\n").strip()

        if not scene:
            print("场景内容不能为空")
            return

        style = input("优化风格（生动/细腻/紧张/浪漫等）: ").strip() or "生动"

        print("\n正在优化...")
        result = self.session.optimize_scene(scene, style)

        print("\n" + "=" * 60)
        print("优化结果")
        print("=" * 60)
        print(result)

    def suggest_plot(self):
        print("\n" + "=" * 60)
        print("情节建议")
        print("=" * 60)

        print("\n正在分析故事并生成建议...")
        result = self.session.suggest_plot()

        print("\n" + "=" * 60)
        print("情节发展方向")
        print("=" * 60)
        print(result)

    def polish_text(self):
        print("\n" + "=" * 60)
        print("文字润色")
        print("=" * 60)

        text = input("请输入需要润色的文字:\n").strip()

        if not text:
            print("文字内容不能为空")
            return

        style = input("润色风格（流畅/华丽/朴实/简洁等）: ").strip() or "流畅"

        print("\n正在润色...")
        result = self.session.polish_text(text, style)

        print("\n" + "=" * 60)
        print("润色结果")
        print("=" * 60)
        print(result)

    def save_and_export(self):
        print("\n" + "=" * 60)
        print("保存和导出")
        print("=" * 60)

        if self.manager.current_novel is None:
            print("当前没有打开的小说")
            return

        if input("是否保存小说进度？(y/n): ").lower() == 'y':
            self.manager.save_novel()
            print(f"✓ 已保存到 {self.manager.workspace_dir}/{self.manager.current_novel.title}.json")

        if input("是否导出为文本文件？(y/n): ").lower() == 'y':
            self.manager.export_to_text()
            print(f"✓ 已导出到 {self.manager.workspace_dir}/{self.manager.current_novel.title}.txt")

    def show_menu(self):
        print("\n" + "=" * 60)
        print("AI小说写作助手 - 功能菜单")
        print("=" * 60)
        print("1. 创建新小说")
        print("2. 章节续写")
        print("3. 对话生成")
        print("4. 场景优化")
        print("5. 情节建议")
        print("6. 文字润色")
        print("7. 生成角色")
        print("8. 生成大纲")
        print("9. 保存和导出")
        print("0. 退出")
        print("=" * 60)

    def run(self):
        self.initialize()

        while True:
            self.show_menu()
            choice = input("\n请选择功能 (0-9): ").strip()

            if choice == '0':
                print("\n感谢使用AI小说写作助手，再见！")
                if self.manager.current_novel:
                    if input("是否保存当前进度？(y/n): ").lower() == 'y':
                        self.save_and_export()
                break
            elif choice == '1':
                self.create_new_novel()
            elif choice == '2':
                if self.manager.current_novel:
                    self.continue_writing()
                else:
                    print("请先创建或加载小说")
            elif choice == '3':
                if self.manager.current_novel:
                    self.generate_dialogue()
                else:
                    print("请先创建或加载小说")
            elif choice == '4':
                if self.manager.current_novel:
                    self.optimize_scene()
                else:
                    print("请先创建或加载小说")
            elif choice == '5':
                if self.manager.current_novel:
                    self.suggest_plot()
                else:
                    print("请先创建或加载小说")
            elif choice == '6':
                self.polish_text()
            elif choice == '7':
                if self.manager.current_novel:
                    self.generate_characters()
                else:
                    print("请先创建或加载小说")
            elif choice == '8':
                if self.manager.current_novel:
                    self.generate_outline()
                else:
                    print("请先创建或加载小说")
            elif choice == '9':
                self.save_and_export()
            else:
                print("无效选择，请重新输入")

            input("\n按回车继续...")

def main():
    app = WritingAssistantApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n\n发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
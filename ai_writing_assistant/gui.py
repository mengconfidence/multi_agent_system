import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk
import os
from config import Config
from ai_providers import WritingAssistant
from novel_manager import NovelManager, WritingSession

class WritingAssistantGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI小说写作助手")
        self.root.geometry("1000x700")

        self.config = Config()
        self.assistant = None
        self.manager = None
        self.session = None

        self.setup_ui()
        self.initialize()

    def setup_ui(self):
        self.root.configure(bg='#f0f0f0')

        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill=tk.X)

        title_label = tk.Label(title_frame, text="AI小说写作助手", font=("微软雅黑", 20, "bold"),
                               fg='white', bg='#2c3e50')
        title_label.pack(pady=15)

        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_panel = tk.Frame(main_frame, bg='white', width=200)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))

        self.create_sidebar(left_panel)

        right_panel = tk.Frame(main_frame, bg='white')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_main_area(right_panel)

        self.status_bar = tk.Label(self.root, text="就绪", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_sidebar(self, parent):
        tk.Label(parent, text="功能菜单", font=("微软雅黑", 12, "bold"), bg='white').pack(pady=10)

        buttons = [
            ("新小说", self.create_new_novel),
            ("章节续写", self.continue_writing),
            ("对话生成", self.show_dialogue_gen),
            ("场景优化", self.show_scene_opt),
            ("情节建议", self.suggest_plot),
            ("文字润色", self.show_polish),
            ("生成角色", self.generate_characters),
            ("生成大纲", self.generate_outline),
            ("保存导出", self.save_and_export)
        ]

        for text, cmd in buttons:
            btn = tk.Button(parent, text=text, command=cmd, width=15,
                           font=("微软雅黑", 10), bg='#3498db', fg='white',
                           relief=tk.FLAT, pady=5)
            btn.pack(pady=2)

        tk.Label(parent, text="小说信息", font=("微软雅黑", 10, "bold"),
                bg='white').pack(pady=(20, 5))

        self.info_text = tk.Text(parent, height=10, width=20, font=("微软雅黑", 9))
        self.info_text.pack(pady=5)

    def create_main_area(self, parent):
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)

        self.main_tab = tk.Frame(notebook, bg='white')
        self.output_tab = tk.Frame(notebook, bg='white')

        notebook.add(self.main_tab, text="写作区")
        notebook.add(self.output_tab, text="输出区")

        self.create_main_tab()
        self.create_output_tab()

    def create_main_tab(self):
        tk.Label(self.main_tab, text="输入内容", font=("微软雅黑", 10, "bold"),
                bg='white').pack(anchor=tk.W, padx=10, pady=(10, 5))

        self.input_text = scrolledtext.ScrolledText(self.main_tab, height=15,
                                                     font=("微软雅黑", 10), wrap=tk.WORD)
        self.input_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        control_frame = tk.Frame(self.main_tab, bg='white')
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(control_frame, text="字数:", bg='white').pack(side=tk.LEFT)
        self.length_spin = tk.Spinbox(control_frame, from_=300, to=2000, width=5)
        self.length_spin.pack(side=tk.LEFT, padx=(0, 10))
        self.length_spin.set(500)

        tk.Label(control_frame, text="风格:", bg='white').pack(side=tk.LEFT)
        self.style_combo = ttk.Combobox(control_frame, width=10,
                                         values=['流畅', '华丽', '朴实', '生动', '细腻'])
        self.style_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.style_combo.set('流畅')

        self.generate_btn = tk.Button(control_frame, text="生成", command=self.generate_content,
                                      bg='#27ae60', fg='white', font=("微软雅黑", 10),
                                      relief=tk.FLAT, padx=20)
        self.generate_btn.pack(side=tk.RIGHT)

    def create_output_tab(self):
        tk.Label(self.output_tab, text="生成结果", font=("微软雅黑", 10, "bold"),
                bg='white').pack(anchor=tk.W, padx=10, pady=(10, 5))

        self.output_text = scrolledtext.ScrolledText(self.output_tab, height=20,
                                                     font=("微软雅黑", 10), wrap=tk.WORD)
        self.output_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        btn_frame = tk.Frame(self.output_tab, bg='white')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(btn_frame, text="复制到剪贴板", command=self.copy_to_clipboard,
                 bg='#3498db', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="追加到写作区", command=self.append_to_input,
                 bg='#9b59b6', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="保存章节", command=self.save_chapter,
                 bg='#27ae60', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=5)

    def initialize(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            api_key = ""

        dialog = tk.Toplevel(self.root)
        dialog.title("设置")
        dialog.geometry("400x150")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="OpenAI API密钥:", font=("微软雅黑", 10)).pack(pady=10)
        api_entry = tk.Entry(dialog, width=40, show='*')
        api_entry.pack(pady=5)
        api_entry.insert(0, api_key)

        def save_settings():
            key = api_entry.get().strip()
            if key:
                self.config.openai_api_key = key
            if not self.config.openai_api_key:
                self.config.default_provider = "mock"
                messagebox.showwarning("警告", "未设置API密钥，将使用模拟模式")
            else:
                self.config.default_provider = "openai"

            self.assistant = WritingAssistant(self.config)
            self.manager = NovelManager(self.config.ensure_workspace())
            self.session = WritingSession(self.assistant, self.manager)
            self.update_status(f"初始化完成，使用 {self.assistant.provider.get_provider_name()}")
            dialog.destroy()

        tk.Button(dialog, text="确定", command=save_settings, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=20).pack(pady=10)

        self.root.wait_window(dialog)

    def update_status(self, message):
        self.status_bar.config(text=message)

    def update_novel_info(self):
        if self.manager and self.manager.current_novel:
            info = self.manager.get_novel_info()
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', f"标题: {info['title']}\n")
            self.info_text.insert(tk.END, f"类型: {info['genre']}\n")
            self.info_text.insert(tk.END, f"风格: {info['style']}\n")
            self.info_text.insert(tk.END, f"章节: {info['chapters']}\n")
            self.info_text.insert(tk.END, f"角色: {info['characters']}\n")
            self.info_text.insert(tk.END, f"字数: {info['word_count']}\n")

    def create_new_novel(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("创建新小说")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="小说标题:", font=("微软雅黑", 10)).pack(pady=5)
        title_entry = tk.Entry(dialog, width=30)
        title_entry.pack(pady=5)

        tk.Label(dialog, text="小说类型:", font=("微软雅黑", 10)).pack(pady=5)
        genre_combo = ttk.Combobox(dialog, width=28, values=['奇幻', '科幻', '言情', '武侠', '悬疑', '都市'])
        genre_combo.pack(pady=5)
        genre_combo.set('奇幻')

        tk.Label(dialog, text="写作风格:", font=("微软雅黑", 10)).pack(pady=5)
        style_combo = ttk.Combobox(dialog, width=28, values=['流畅', '华丽', '朴实', '生动', '细腻'])
        style_combo.pack(pady=5)
        style_combo.set('流畅')

        def create():
            title = title_entry.get().strip() or "未命名小说"
            genre = genre_combo.get()
            style = style_combo.get()

            self.session.start_new_novel(title, genre, style)
            self.config.set_novel_info(title, genre, style)
            self.update_novel_info()
            self.update_status(f"小说《{title}》创建成功")
            dialog.destroy()

        tk.Button(dialog, text="创建", command=create, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=30).pack(pady=15)

    def generate_content(self):
        if not self.session:
            messagebox.showerror("错误", "请先初始化AI助手")
            return

        input_text = self.input_text.get('1.0', tk.END).strip()
        length = int(self.length_spin.get())
        style = self.style_combo.get()

        if not input_text:
            messagebox.showwarning("警告", "请输入内容")
            return

        self.update_status("正在生成...")
        self.generate_btn.config(state=tk.DISABLED)

        try:
            result = self.session.continue_chapter(input_text, length)
            self.output_text.delete('1.0', tk.END)
            self.output_text.insert('1.0', result)
            self.update_status("生成完成")
        except Exception as e:
            messagebox.showerror("错误", str(e))
            self.update_status("生成失败")
        finally:
            self.generate_btn.config(state=tk.NORMAL)

    def continue_writing(self):
        self.create_new_novel()

    def show_dialogue_gen(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("对话生成")
        dialog.geometry("500x350")
        dialog.transient(self.root)

        tk.Label(dialog, text="角色1:", font=("微软雅黑", 10)).pack(pady=5)
        char1_entry = tk.Entry(dialog, width=40)
        char1_entry.pack(pady=5)

        tk.Label(dialog, text="角色2:", font=("微软雅黑", 10)).pack(pady=5)
        char2_entry = tk.Entry(dialog, width=40)
        char2_entry.pack(pady=5)

        tk.Label(dialog, text="情境描述:", font=("微软雅黑", 10)).pack(pady=5)
        situation_entry = tk.Entry(dialog, width=40)
        situation_entry.pack(pady=5)

        result_text = scrolledtext.ScrolledText(dialog, height=8, font=("微软雅黑", 10))
        result_text.pack(pady=10, padx=10, fill=tk.BOTH)

        def generate():
            char1 = char1_entry.get().strip()
            char2 = char2_entry.get().strip()
            situation = situation_entry.get().strip() or "两人相遇"

            if not char1 or not char2:
                messagebox.showwarning("警告", "请输入两个角色名")
                return

            self.update_status("正在生成对话...")
            try:
                result = self.session.generate_dialogue(char1, char2, situation)
                result_text.delete('1.0', tk.END)
                result_text.insert('1.0', result)
                self.update_status("对话生成完成")
            except Exception as e:
                messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="生成", command=generate, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=30).pack(pady=10)

    def show_scene_opt(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("场景优化")
        dialog.geometry("500x400")
        dialog.transient(self.root)

        tk.Label(dialog, text="原始场景:", font=("微软雅黑", 10)).pack(pady=5)
        scene_input = scrolledtext.ScrolledText(dialog, height=8, font=("微软雅黑", 10))
        scene_input.pack(pady=5, padx=10, fill=tk.BOTH)

        tk.Label(dialog, text="优化风格:", font=("微软雅黑", 10)).pack(pady=5)
        style_combo = ttk.Combobox(dialog, width=20, values=['生动', '细腻', '紧张', '浪漫', '恐怖'])
        style_combo.pack(pady=5)
        style_combo.set('生动')

        tk.Label(dialog, text="优化结果:", font=("微软雅黑", 10)).pack(pady=5)
        result_text = scrolledtext.ScrolledText(dialog, height=8, font=("微软雅黑", 10))
        result_text.pack(pady=5, padx=10, fill=tk.BOTH)

        def optimize():
            scene = scene_input.get('1.0', tk.END).strip()
            style = style_combo.get()

            if not scene:
                messagebox.showwarning("警告", "请输入场景内容")
                return

            self.update_status("正在优化场景...")
            try:
                result = self.session.optimize_scene(scene, style)
                result_text.delete('1.0', tk.END)
                result_text.insert('1.0', result)
                self.update_status("场景优化完成")
            except Exception as e:
                messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="优化", command=optimize, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=30).pack(pady=10)

    def suggest_plot(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        self.update_status("正在分析并生成情节建议...")
        try:
            result = self.session.suggest_plot()
            self.output_text.delete('1.0', tk.END)
            self.output_text.insert('1.0', result)
            self.update_status("情节建议生成完成")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_polish(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("文字润色")
        dialog.geometry("500x400")
        dialog.transient(self.root)

        tk.Label(dialog, text="原始文字:", font=("微软雅黑", 10)).pack(pady=5)
        text_input = scrolledtext.ScrolledText(dialog, height=8, font=("微软雅黑", 10))
        text_input.pack(pady=5, padx=10, fill=tk.BOTH)

        tk.Label(dialog, text="润色风格:", font=("微软雅黑", 10)).pack(pady=5)
        style_combo = ttk.Combobox(dialog, width=20, values=['流畅', '华丽', '朴实', '简洁'])
        style_combo.pack(pady=5)
        style_combo.set('流畅')

        tk.Label(dialog, text="润色结果:", font=("微软雅黑", 10)).pack(pady=5)
        result_text = scrolledtext.ScrolledText(dialog, height=8, font=("微软雅黑", 10))
        result_text.pack(pady=5, padx=10, fill=tk.BOTH)

        def polish():
            text = text_input.get('1.0', tk.END).strip()
            style = style_combo.get()

            if not text:
                messagebox.showwarning("警告", "请输入文字内容")
                return

            self.update_status("正在润色...")
            try:
                result = self.session.polish_text(text, style)
                result_text.delete('1.0', tk.END)
                result_text.insert('1.0', result)
                self.update_status("润色完成")
            except Exception as e:
                messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="润色", command=polish, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=30).pack(pady=10)

    def generate_characters(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        num = 3
        self.update_status("正在生成角色...")
        try:
            result = self.session.generate_outline.__self__.assistant.generate(
                f"为{self.config.novel_context['genre']}类型小说生成{num}个主要角色")
            self.output_text.delete('1.0', tk.END)
            self.output_text.insert('1.0', result)
            self.update_status("角色生成完成")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def generate_outline(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("生成大纲")
        dialog.geometry("300x150")
        dialog.transient(self.root)

        tk.Label(dialog, text="章节数量:", font=("微软雅黑", 10)).pack(pady=10)
        num_entry = tk.Entry(dialog, width=10)
        num_entry.pack(pady=5)
        num_entry.insert(0, "10")

        def gen():
            num = int(num_entry.get())
            self.update_status("正在生成大纲...")
            try:
                result = self.session.generate_outline(num)
                self.output_text.delete('1.0', tk.END)
                self.output_text.insert('1.0', result)
                self.update_status("大纲生成完成")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="生成", command=gen, bg='#27ae60',
                 fg='white', relief=tk.FLAT, padx=30).pack(pady=10)

    def save_and_export(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        self.manager.save_novel()
        self.manager.export_to_text()
        self.update_status("保存成功")
        messagebox.showinfo("成功", "小说已保存和导出")

    def copy_to_clipboard(self):
        text = self.output_text.get('1.0', tk.END)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.update_status("已复制到剪贴板")

    def append_to_input(self):
        text = self.output_text.get('1.0', tk.END)
        self.input_text.insert(tk.END, text)
        self.update_status("已追加到写作区")

    def save_chapter(self):
        if not self.manager or not self.manager.current_novel:
            messagebox.showwarning("警告", "请先创建小说")
            return

        text = self.output_text.get('1.0', tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "没有内容可保存")
            return

        chapter_num = len(self.manager.current_novel.chapters) + 1
        self.manager.add_chapter(chapter_num, f"第{chapter_num}章", text)
        self.update_novel_info()
        self.update_status(f"第{chapter_num}章已保存")

    def run(self):
        self.root.mainloop()

def main():
    app = WritingAssistantGUI()
    app.run()

if __name__ == "__main__":
    main()
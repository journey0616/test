import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

class StickyNotesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("桌面便签")
        self.root.geometry("800x600")
        
        # 设置窗口图标（如果有的话）
        try:
            self.root.iconbitmap('icon.ico')  # 如果有图标文件的话
        except:
            pass
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建便签容器
        self.notes_frame = tk.Frame(root)
        self.notes_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 存储便签对象的列表
        self.notes = []
        
        # 加载已保存的便签
        self.load_notes()
        
        # 创建第一个空白便签
        if not self.notes:
            self.add_note()

    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="新建便签", command=self.add_note, accelerator="Ctrl+N")
        file_menu.add_separator()
        file_menu.add_command(label="保存所有", command=self.save_all_notes, accelerator="Ctrl+S")
        file_menu.add_command(label="导入", command=self.import_notes)
        file_menu.add_command(label="导出", command=self.export_notes)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing)

    def create_toolbar(self):
        """创建工具栏"""
        toolbar = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        tk.Button(toolbar, text="新建", command=self.add_note).pack(side=tk.LEFT, padx=2, pady=2)
        tk.Button(toolbar, text="保存", command=self.save_all_notes).pack(side=tk.LEFT, padx=2, pady=2)
        tk.Button(toolbar, text="删除选中", command=self.delete_selected_note).pack(side=tk.LEFT, padx=2, pady=2)

    def add_note(self):
        """添加新的便签"""
        note_frame = StickyNote(self.notes_frame, self)
        self.notes.append(note_frame)
        note_frame.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.BOTH, expand=True)

    def remove_note(self, note_frame):
        """从列表中移除便签"""
        if note_frame in self.notes:
            self.notes.remove(note_frame)
    
    def save_all_notes(self):
        """保存所有便签到文件"""
        notes_data = []
        for i, note in enumerate(self.notes):
            note_data = {
                'id': i,
                'text': note.text_area.get(1.0, tk.END),
                'color': note.bg_color,
                'position': note.winfo_x(),
                'size': (note.winfo_width(), note.winfo_height())
            }
            notes_data.append(note_data)
        
        # 保存到默认文件
        try:
            with open('notes_data.json', 'w', encoding='utf-8') as f:
                json.dump(notes_data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("保存成功", "所有便签已保存！")
        except Exception as e:
            messagebox.showerror("保存失败", f"无法保存便签：{str(e)}")

    def load_notes(self):
        """从文件加载便签"""
        if os.path.exists('notes_data.json'):
            try:
                with open('notes_data.json', 'r', encoding='utf-8') as f:
                    notes_data = json.load(f)
                
                for note_data in notes_data:
                    note_frame = StickyNote(
                        self.notes_frame, 
                        self, 
                        initial_text=note_data.get('text', ''),
                        bg_color=note_data.get('color', '#FFFFCC')
                    )
                    self.notes.append(note_frame)
                    note_frame.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.BOTH, expand=True)
            except Exception as e:
                messagebox.showerror("加载失败", f"无法加载便签：{str(e)}")

    def delete_selected_note(self):
        """删除当前选中的便签"""
        focused_widget = self.root.focus_get()
        for note in self.notes:
            if isinstance(focused_widget, type(note.text_area)) and focused_widget == note.text_area:
                result = messagebox.askyesno("确认删除", "确定要删除这个便签吗？")
                if result:
                    note.destroy()
                    self.remove_note(note)
                break
        else:
            messagebox.showinfo("提示", "请先点击要删除的便签！")

    def import_notes(self):
        """从文件导入便签"""
        file_path = filedialog.askopenfilename(
            title="选择要导入的便签文件",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    notes_data = json.load(f)
                
                # 清空当前便签
                for note in self.notes:
                    note.destroy()
                self.notes.clear()
                
                # 加载新便签
                for note_data in notes_data:
                    note_frame = StickyNote(
                        self.notes_frame, 
                        self, 
                        initial_text=note_data.get('text', ''),
                        bg_color=note_data.get('color', '#FFFFCC')
                    )
                    self.notes.append(note_frame)
                    note_frame.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.BOTH, expand=True)
                
                messagebox.showinfo("导入成功", "便签已成功导入！")
            except Exception as e:
                messagebox.showerror("导入失败", f"无法导入便签：{str(e)}")

    def export_notes(self):
        """导出便签到文件"""
        notes_data = []
        for i, note in enumerate(self.notes):
            note_data = {
                'id': i,
                'text': note.text_area.get(1.0, tk.END),
                'color': note.bg_color,
                'timestamp': datetime.now().isoformat()
            }
            notes_data.append(note_data)
        
        file_path = filedialog.asksaveasfilename(
            title="保存便签文件",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(notes_data, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("导出成功", "便签已成功导出！")
            except Exception as e:
                messagebox.showerror("导出失败", f"无法导出便签：{str(e)}")

    def on_closing(self):
        """关闭应用程序前的操作"""
        self.save_all_notes()
        self.root.quit()


class StickyNote(tk.Frame):
    def __init__(self, parent, controller, initial_text="", bg_color="#FFFFCC"):
        super().__init__(parent, relief=tk.RAISED, bd=2)
        self.controller = controller
        self.bg_color = bg_color
        self.configure(bg=bg_color)
        
        # 创建标题栏
        title_bar = tk.Frame(self, bg="#CCCCCC", height=25)
        title_bar.pack(fill=tk.X, padx=1, pady=1)
        title_bar.pack_propagate(False)
        
        # 标题标签
        self.title_label = tk.Label(title_bar, text="📝 便签", bg="#CCCCCC", font=("Arial", 9))
        self.title_label.pack(side=tk.LEFT, padx=5)
        
        # 颜色选择按钮
        color_btn = tk.Button(
            title_bar, 
            text="🎨", 
            command=self.change_color,
            width=2,
            height=1,
            font=("Arial", 8),
            bg="#CCCCCC",
            relief=tk.FLAT
        )
        color_btn.pack(side=tk.RIGHT, padx=2)
        
        # 删除按钮
        close_btn = tk.Button(
            title_bar, 
            text="✕", 
            command=self.close_note,
            width=2,
            height=1,
            font=("Arial", 8),
            bg="#CCCCCC",
            relief=tk.FLAT
        )
        close_btn.pack(side=tk.RIGHT, padx=2)
        
        # 文本区域
        self.text_area = tk.Text(
            self, 
            wrap=tk.WORD, 
            font=("Arial", 12),
            bg=bg_color,
            relief=tk.FLAT,
            undo=True,
            maxundo=20
        )
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # 添加滚动条
        scrollbar = tk.Scrollbar(self.text_area)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text_area.yview)
        
        # 插入初始文本
        if initial_text:
            self.text_area.insert(1.0, initial_text)
        
        # 绑定键盘事件
        self.text_area.bind('<Control-s>', lambda e: controller.save_all_notes())
        self.text_area.bind('<Control-n>', lambda e: controller.add_note())

    def change_color(self):
        """改变便签颜色"""
        colors = ["#FFFFCC", "#CCFFCC", "#FFCCCC", "#CCCCFF", "#FFCCFF", "#CCFFFF"]
        current_idx = colors.index(self.bg_color) if self.bg_color in colors else 0
        next_idx = (current_idx + 1) % len(colors)
        self.bg_color = colors[next_idx]
        
        self.configure(bg=self.bg_color)
        self.text_area.configure(bg=self.bg_color)

    def close_note(self):
        """关闭当前便签"""
        result = messagebox.askyesno("确认删除", "确定要删除这个便签吗？")
        if result:
            self.destroy()
            self.controller.remove_note(self)


def main():
    root = tk.Tk()
    app = StickyNotesApp(root)
    
    # 处理窗口关闭事件
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # 运行应用
    root.mainloop()


if __name__ == "__main__":
    main()
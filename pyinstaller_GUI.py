import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import subprocess

class PyInstallerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PyInstaller 打包工具 v5.0")
        self.geometry("800x650")
        
        self.script_path = ""
        self.icon_path = ""
        self.dist_path = ""
        self.work_path = ""
        self.add_data_list = []

        # Tkinter 變數
        self.onefile_var = tk.BooleanVar(value=False)
        self.noconsole_var = tk.BooleanVar(value=False)
        self.clean_var = tk.BooleanVar(value=False)
        self.debug_var = tk.BooleanVar(value=False)

        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # 1. 檔案與設定
        file_options_frame = ttk.LabelFrame(main_frame, text="1. 檔案與設定", padding="10")
        file_options_frame.pack(fill="x", pady=10)

        ttk.Label(file_options_frame, text="腳本檔案 (.py):").grid(row=0, column=0, sticky="w", pady=5)
        self.path_label = ttk.Label(file_options_frame, text="請選擇 .py 檔案...")
        self.path_label.grid(row=0, column=1, sticky="w", padx=5)
        select_button = ttk.Button(file_options_frame, text="瀏覽...", command=self.select_file)
        select_button.grid(row=0, column=2, padx=5)
        
        ttk.Label(file_options_frame, text="輸出名稱 (--name):").grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(file_options_frame)
        self.name_entry.grid(row=1, column=1, columnspan=2, sticky="ew", padx=5)

        # 2. PyInstaller 選項
        options_frame = ttk.LabelFrame(main_frame, text="2. PyInstaller 選項", padding="10")
        options_frame.pack(fill="x", pady=10)
        
        base_options_frame = ttk.Frame(options_frame)
        base_options_frame.pack(fill="x")
        ttk.Checkbutton(base_options_frame, text="--onefile (單一執行檔)", variable=self.onefile_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--noconsole (無視窗模式)", variable=self.noconsole_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--clean (清除暫存)", variable=self.clean_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--debug (顯示除錯)", variable=self.debug_var).pack(side="left", padx=5)

        output_frame = ttk.LabelFrame(options_frame, text="輸出路徑與圖示", padding="10")
        output_frame.pack(fill="x", pady=10)
        
        ttk.Label(output_frame, text="輸出路徑 (--distpath):").grid(row=0, column=0, sticky="w", pady=5)
        self.dist_label = ttk.Label(output_frame, text="保持預設")
        self.dist_label.grid(row=0, column=1, sticky="w", padx=5)
        ttk.Button(output_frame, text="瀏覽...", command=self.select_dist_path).grid(row=0, column=2, padx=5)
        
        ttk.Label(output_frame, text="工作路徑 (--workpath):").grid(row=1, column=0, sticky="w", pady=5)
        self.work_label = ttk.Label(output_frame, text="保持預設")
        self.work_label.grid(row=1, column=1, sticky="w", padx=5)
        ttk.Button(output_frame, text="瀏覽...", command=self.select_work_path).grid(row=1, column=2, padx=5)
        
        ttk.Label(output_frame, text="圖示 (.ico):").grid(row=2, column=0, sticky="w", pady=5)
        self.icon_label = ttk.Label(output_frame, text="請選擇 .ico 檔案...")
        self.icon_label.grid(row=2, column=1, sticky="w", padx=5)
        select_icon_button = ttk.Button(output_frame, text="瀏覽...", command=self.select_icon)
        select_icon_button.grid(row=2, column=2, padx=5)

        add_data_frame = ttk.LabelFrame(options_frame, text="額外資料 (--add-data)", padding="10")
        add_data_frame.pack(fill="x", pady=10)
        
        self.add_data_listbox = tk.Listbox(add_data_frame, height=5, width=50)
        self.add_data_listbox.pack(side="left", fill="both", expand=True)
        
        add_data_button_frame = ttk.Frame(add_data_frame)
        add_data_button_frame.pack(side="right", padx=10)
        ttk.Button(add_data_button_frame, text="新增檔案", command=self.add_data_file).pack(fill="x", pady=2)
        ttk.Button(add_data_button_frame, text="新增資料夾", command=self.add_data_folder).pack(fill="x", pady=2)
        ttk.Button(add_data_button_frame, text="移除", command=self.remove_add_data).pack(fill="x", pady=2)

        # 3. 建立批次檔與打包
        pack_button = ttk.Button(main_frame, text="3. 建立打包批次檔", command=self.create_and_save_bat)
        pack_button.pack(fill="x", pady=10)

        # 輸出資訊區域
        output_frame = ttk.LabelFrame(main_frame, text="輸出", padding="10")
        output_frame.pack(fill="both", expand=True, pady=10)
        
        self.output_text = tk.Text(output_frame, wrap="word", height=10)
        self.output_text.pack(fill="both", expand=True)

    def select_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Python 檔案", "*.py")])
        if file_path:
            self.script_path = file_path
            self.path_label.config(text=os.path.basename(self.script_path))
            default_name = os.path.splitext(os.path.basename(file_path))[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, default_name)

    def select_icon(self):
        file_path = filedialog.askopenfilename(filetypes=[("圖示檔案", "*.ico")])
        if file_path:
            self.icon_path = file_path
            self.icon_label.config(text=os.path.basename(self.icon_path))

    def select_dist_path(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.dist_path = folder_path
            self.dist_label.config(text=self.dist_path)

    def select_work_path(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.work_path = folder_path
            self.work_label.config(text=self.work_path)

    def add_data_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            dest = os.path.basename(file_path)
            self.add_data_list.append(f"{file_path}{os.pathsep}{dest}")
            self.add_data_listbox.insert(tk.END, f"{file_path} -> {dest}")

    def add_data_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            dest = os.path.basename(folder_path)
            self.add_data_list.append(f"{folder_path}{os.pathsep}{dest}")
            self.add_data_listbox.insert(tk.END, f"{folder_path} -> {dest}")

    def remove_add_data(self):
        selected_indices = self.add_data_listbox.curselection()
        if not selected_indices:
            return
        
        for index in reversed(selected_indices):
            self.add_data_listbox.delete(index)
            self.add_data_list.pop(index)

    def create_and_save_bat(self):
        if not self.script_path:
            messagebox.showerror("錯誤", "請先選擇一個 .py 檔案！")
            return

        # 準備指令
        command = ["pyinstaller", f'"{self.script_path}"']
        
        output_name = self.name_entry.get().strip()
        if output_name:
            command.extend(["--name", f'"{output_name}"'])
        
        if self.onefile_var.get():
            command.append("--onefile")
        if self.noconsole_var.get():
            command.append("--noconsole")
        if self.clean_var.get():
            command.append("--clean")
        if self.debug_var.get():
            command.append("--debug")
        if self.icon_path:
            command.extend(["--icon", f'"{self.icon_path}"'])
        if self.dist_path:
            command.extend(["--distpath", f'"{self.dist_path}"'])
        if self.work_path:
            command.extend(["--workpath", f'"{self.work_path}"'])
            
        for item in self.add_data_list:
            command.extend(["--add-data", f'"{item}"'])

        # 彈出對話框讓使用者選擇儲存路徑
        bat_file_path = filedialog.asksaveasfilename(
            defaultextension=".bat",
            filetypes=[("批次檔", "*.bat")],
            initialdir=os.path.join(os.path.expanduser('~'), 'Downloads'),
            initialfile='build_script.bat'
        )

        if not bat_file_path:
            return # 使用者取消了操作

        # 建立 .bat 檔
        try:
            with open(bat_file_path, "w", encoding='utf-8') as f:
                f.write("@echo off\n")
                f.write("chcp 65001\n")
                f.write("echo 正在執行 PyInstaller 指令...\n")
                f.write(f"echo {' '.join(command)}\n")
                f.write(f"{' '.join(command)}\n")
                f.write("echo. & echo 按任意鍵繼續...\n")
                f.write("pause > NUL\n")

            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, f"已成功建立打包批次檔：{bat_file_path}\n\n")
            self.output_text.insert(tk.END, "請雙擊此檔案開始打包。\n")
            self.output_text.see(tk.END)
            self.update_idletasks()

            messagebox.showinfo(
                "批次檔已建立",
                f"打包批次檔已成功建立於：\n{bat_file_path}\n\n請自行執行此檔案開始打包。\n"
            )

        except Exception as e:
            messagebox.showerror("錯誤", f"建立批次檔時發生意外錯誤：{e}")


if __name__ == "__main__":
    app = PyInstallerGUI()
    app.mainloop()
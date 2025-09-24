import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import subprocess

class NuitkaGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nuitka 打包工具")
        self.geometry("800x650")
        
        self.script_path = ""
        self.icon_path = ""
        self.add_data_list = []

        # Tkinter 變數
        self.onefile_var = tk.BooleanVar(value=False)
        self.standalone_var = tk.BooleanVar(value=True) # Nuitka 預設為 standalone
        self.disable_console_var = tk.BooleanVar(value=False)
        self.mingw_var = tk.BooleanVar(value=False)
        self.output_dir_var = tk.StringVar(value="")
        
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
        
        ttk.Label(file_options_frame, text="輸出名稱 (--output-filename):").grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(file_options_frame)
        self.name_entry.grid(row=1, column=1, columnspan=2, sticky="ew", padx=5)

        # 2. Nuitka 選項
        options_frame = ttk.LabelFrame(main_frame, text="2. Nuitka 選項", padding="10")
        options_frame.pack(fill="x", pady=10)
        
        base_options_frame = ttk.Frame(options_frame)
        base_options_frame.pack(fill="x")
        ttk.Checkbutton(base_options_frame, text="--onefile (單一執行檔)", variable=self.onefile_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--standalone (獨立執行模式)", variable=self.standalone_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--windows-disable-console (無視窗模式)", variable=self.disable_console_var).pack(side="left", padx=5)
        ttk.Checkbutton(base_options_frame, text="--mingw64 (使用MinGW64)", variable=self.mingw_var).pack(side="left", padx=5)
        
        output_frame = ttk.LabelFrame(options_frame, text="輸出路徑與圖示", padding="10")
        output_frame.pack(fill="x", pady=10)
        
        ttk.Label(output_frame, text="輸出資料夾 (--output-dir):").grid(row=0, column=0, sticky="w", pady=5)
        self.output_dir_label = ttk.Label(output_frame, textvariable=self.output_dir_var)
        self.output_dir_label.grid(row=0, column=1, sticky="w", padx=5)
        ttk.Button(output_frame, text="瀏覽...", command=self.select_output_dir).grid(row=0, column=2, padx=5)
        
        ttk.Label(output_frame, text="圖示 (.ico):").grid(row=1, column=0, sticky="w", pady=5)
        self.icon_label = ttk.Label(output_frame, text="請選擇 .ico 檔案...")
        self.icon_label.grid(row=1, column=1, sticky="w", padx=5)
        select_icon_button = ttk.Button(output_frame, text="瀏覽...", command=self.select_icon)
        select_icon_button.grid(row=1, column=2, padx=5)

        add_data_frame = ttk.LabelFrame(options_frame, text="額外資料 (--include-data-files)", padding="10")
        add_data_frame.pack(fill="x", pady=10)
        
        self.add_data_listbox = tk.Listbox(add_data_frame, height=5, width=50)
        self.add_data_listbox.pack(side="left", fill="both", expand=True)
        
        add_data_button_frame = ttk.Frame(add_data_frame)
        add_data_button_frame.pack(side="right", padx=10)
        ttk.Button(add_data_button_frame, text="新增檔案", command=self.add_data_file).pack(fill="x", pady=2)
        ttk.Button(add_data_button_frame, text="新增資料夾", command=self.add_data_folder).pack(fill="x", pady=2)
        ttk.Button(add_data_button_frame, text="移除", command=self.remove_add_data).pack(fill="x", pady=2)

        # 3. 建立批次檔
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

    def select_output_dir(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.output_dir_var.set(folder_path)

    def add_data_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            dest = os.path.basename(file_path)
            self.add_data_list.append(f"{file_path}={dest}")
            self.add_data_listbox.insert(tk.END, f"{file_path} -> {dest}")

    def add_data_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            dest = os.path.basename(folder_path)
            self.add_data_list.append(f"{folder_path}={dest}")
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
        command = ["nuitka", f'"{self.script_path}"']
        
        if self.onefile_var.get():
            command.append("--onefile")
        if self.standalone_var.get():
            command.append("--standalone")
        if self.disable_console_var.get():
            command.append("--windows-disable-console")
        if self.mingw_var.get():
            command.append("--mingw64")
        
        output_name = self.name_entry.get().strip()
        if output_name:
            command.extend(["--output-filename", f'"{output_name}"'])
            
        if self.icon_path:
            command.extend(["--windows-icon-path", f'"{self.icon_path}"'])

        if self.output_dir_var.get():
            command.extend(["--output-dir", f'"{self.output_dir_var.get()}"'])
            
        for item in self.add_data_list:
            command.extend(["--include-data-files", f'"{item}"'])

        # 彈出對話框讓使用者選擇儲存路徑
        bat_file_path = filedialog.asksaveasfilename(
            defaultextension=".bat",
            filetypes=[("批次檔", "*.bat")],
            initialdir=os.path.dirname(self.script_path) if self.script_path else os.path.expanduser('~'),
            initialfile='build_nuitka.bat'
        )

        if not bat_file_path:
            return # 使用者取消了操作

        # 建立 .bat 檔
        try:
            with open(bat_file_path, "w", encoding='utf-8') as f:
                f.write("@echo off\n")
                f.write("chcp 65001\n")
                f.write("echo 正在執行 Nuitka 指令...\n")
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
    app = NuitkaGUI()
    app.mainloop()
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


def matrix_builder(letter_list, n_rows, column_n, with_separation=True, header_row_n=0, empty_rows_between_groups=0):
    matrix = []
    for row_n in range(1, n_rows, column_n):
        for letter in letter_list:
            if letter != "":
                row = []
                for n in range(column_n):
                    row.append(f"{letter}{row_n + n + header_row_n}")
                    if with_separation:
                        row.append("")
                matrix.append(row)
            else:
                matrix.append(["" for _ in range(column_n)])

        # Add empty rows between groups (after all letters for current row_n)
        if empty_rows_between_groups > 0 and row_n + column_n <= n_rows:
            for _ in range(empty_rows_between_groups):
                matrix.append(["" for _ in range(column_n)])

    return matrix


def write_to_csv(filename, matrix):
    with open(filename, "w", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerows(matrix)


class MatrixBuilderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("竖版转横版目录转换器")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)

        # Set style
        style = ttk.Style()
        style.theme_use('clam')

        # Configure colors
        self.bg_color = "#f5f5f5"
        self.accent_color = "#4a90d9"
        self.root.configure(bg=self.bg_color)

        style.configure('TFrame', background=self.bg_color)
        style.configure('TLabel', background=self.bg_color, font=('Segoe UI', 10))
        style.configure('TButton', font=('Segoe UI', 10), padding=6)
        style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'))
        style.configure('Accent.TButton', background=self.accent_color, foreground='white')

        self.create_widgets()
        self.load_defaults()

    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="竖版转横版目录转换器", style='Header.TLabel')
        title_label.pack(pady=(0, 20))

        # Left panel - Settings (fixed width)
        left_frame = ttk.Frame(main_frame, width=350)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_frame.pack_propagate(False)

        # Settings section
        settings_frame = ttk.LabelFrame(left_frame, text="设置", padding="15")
        settings_frame.pack(fill=tk.X, pady=(0, 15))

        # Info button and help
        help_btn = ttk.Button(settings_frame, text="?", command=self.show_help, width=2)
        help_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Letter List
        ttk.Label(settings_frame, text="字母列表 (逗号分隔 / 如 d,c,b):").pack(anchor=tk.W, pady=(0, 5))
        self.letter_list_var = tk.StringVar()
        letter_entry = ttk.Entry(settings_frame, textvariable=self.letter_list_var, width=40)
        letter_entry.pack(fill=tk.X, pady=(0, 12))

        # Number of Rows
        ttk.Label(settings_frame, text="行数 (1-10000):").pack(anchor=tk.W, pady=(0, 5))
        self.n_rows_var = tk.StringVar()
        n_rows_spinbox = ttk.Spinbox(settings_frame, from_=1, to=10000, textvariable=self.n_rows_var, width=38)
        n_rows_spinbox.pack(fill=tk.X, pady=(0, 12))

        # Number of Columns
        ttk.Label(settings_frame, text="列数 (1-100):").pack(anchor=tk.W, pady=(0, 5))
        self.column_n_var = tk.StringVar()
        column_spinbox = ttk.Spinbox(settings_frame, from_=1, to=100, textvariable=self.column_n_var, width=38)
        column_spinbox.pack(fill=tk.X, pady=(0, 12))

        # Header Row Offset
        ttk.Label(settings_frame, text="表头行数 (无表头请输入0):").pack(anchor=tk.W, pady=(0, 5))
        self.header_row_n_var = tk.StringVar()
        header_spinbox = ttk.Spinbox(settings_frame, from_=0, to=1000, textvariable=self.header_row_n_var, width=38)
        header_spinbox.pack(fill=tk.X, pady=(0, 12))

        # With Separation
        self.with_separation_var = tk.BooleanVar()
        separation_check = ttk.Checkbutton(settings_frame, text="添加分隔列", variable=self.with_separation_var)
        separation_check.pack(anchor=tk.W, pady=(0, 10))

        # Add Prefix (always enabled by default)
        prefix_frame = ttk.Frame(settings_frame)
        prefix_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(prefix_frame, text="前缀:").pack(side=tk.LEFT)
        self.prefix_entry = ttk.Entry(prefix_frame, textvariable=tk.StringVar(value="="), width=10)
        self.prefix_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Empty Rows Between Groups (after every column_n rows)
        empty_rows_frame = ttk.Frame(settings_frame)
        empty_rows_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(empty_rows_frame, text="组间空行:").pack(side=tk.LEFT)
        self.empty_rows_var = tk.StringVar(value="0")
        empty_rows_spinbox = ttk.Spinbox(empty_rows_frame, from_=0, to=10, textvariable=self.empty_rows_var, width=5)
        empty_rows_spinbox.pack(side=tk.LEFT, padx=(10, 0))

        # Preview Options
        self.preview_limit_var = tk.IntVar(value=20)

        # Buttons frame
        buttons_frame = ttk.Frame(left_frame)
        buttons_frame.pack(fill=tk.X)

        self.generate_btn = ttk.Button(buttons_frame, text="Generate / 生成", command=self.generate_matrix)
        self.generate_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.copy_btn = ttk.Button(buttons_frame, text="Copy / 复制", command=self.copy_to_clipboard, state=tk.DISABLED)
        self.copy_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        self.export_btn = ttk.Button(buttons_frame, text="Export CSV / 导出", command=self.export_csv, state=tk.DISABLED)
        self.export_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        # Right panel - Preview
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        preview_frame = ttk.LabelFrame(right_frame, text="预览", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True)

        # Save reference for updating title
        self.preview_frame = preview_frame

        # Treeview for preview - dynamic columns will be set after generation
        self.tree = ttk.Treeview(preview_frame, show='headings', height=20)

        # Scrollbar
        scrollbar_y = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')

        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)

        # Status bar
        self.status_var = tk.StringVar(value="Ready / 就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def load_defaults(self):
        self.letter_list_var.set("d,c,b")
        self.n_rows_var.set("3610")
        self.column_n_var.set("8")
        self.header_row_n_var.set("0")
        self.with_separation_var.set(False)

    def show_help(self):
        help_text = """帮助说明：

1. 字母列表：竖版目录的列标识符，用逗号分隔
   例：d,c,b 表示三列数据

2. 行数：数据总行数，上限10000

3. 列数：每组的列数，上限100
   例：每8列为一组

4. 表头行数：Excel表头行数，用于编号偏移，无表头填0

5. 添加分隔列：在每列数据后添加空列

6. 前缀：在每个字母前添加的字符
   例：= 会生成 =d1, =d2...

7. 组间空行：每组数据之后的空行数

8. 验证规则：
   - 字母列表最多9个
   - 行数≤10000
   - 列数≤100"""
        messagebox.showinfo("帮助 / Help", help_text)

    def generate_matrix(self):
        try:
            # Parse letter list
            letter_str = self.letter_list_var.get().strip()
            if not letter_str:
                messagebox.showerror("Error", "Letter List cannot be empty!\n字母列表不能为空！")
                return
            letter_list = [s.strip() for s in letter_str.split(',')]

            # Validate letter_list: must be 1-9 letters
            if len(letter_list) > 9:
                messagebox.showerror("Error", "Letter List must have less than 10 items!\n字母列表不能超过9个！")
                return

            # Validate letters (must be single letter or =letter or #letter)
            for letter in letter_list:
                if letter and not letter[0] in ['=', '#'] and (len(letter) != 1 or not letter.isalpha()):
                    messagebox.showerror("Error", "Invalid letter format! Each letter must be a single letter (e.g., d, c, b) or with prefix (e.g., =d, #c)\n字母格式无效！")
                    return

            # Validate and get numeric values
            try:
                n_rows = int(self.n_rows_var.get()) if self.n_rows_var.get().strip() else 3610
            except ValueError:
                n_rows = 3610

            # Validate n_rows <= 10000
            if n_rows > 10000:
                messagebox.showerror("Error", "Number of Rows cannot exceed 10000!\n行数不能超过10000！")
                return

            try:
                column_n = int(self.column_n_var.get()) if self.column_n_var.get().strip() else 8
            except ValueError:
                column_n = 8

            # Validate column_n <= 100
            if column_n > 100:
                messagebox.showerror("Error", "Number of Columns cannot exceed 100!\n列数不能超过100！")
                return

            try:
                header_row_n = int(self.header_row_n_var.get()) if self.header_row_n_var.get().strip() else 1
            except ValueError:
                header_row_n = 1

            with_separation = self.with_separation_var.get()

            # Get empty rows between groups
            try:
                empty_rows_between_groups = int(self.empty_rows_var.get()) if self.empty_rows_var.get().strip() else 0
            except ValueError:
                empty_rows_between_groups = 0

            # Always add prefix
            prefix = self.prefix_entry.get().strip() if self.prefix_entry.get().strip() else "="
            letter_list = [prefix + letter if letter else "" for letter in letter_list]

            # Generate matrix
            self.matrix = matrix_builder(letter_list, n_rows, column_n, with_separation, header_row_n, empty_rows_between_groups)

            # Update preview (based on current preview limit setting)
            self.update_preview()

            # Enable buttons
            self.export_btn.config(state=tk.NORMAL)
            self.copy_btn.config(state=tk.NORMAL)

            # Update status
            total_rows = len(self.matrix)
            total_cols = len(self.matrix[0]) if self.matrix else 0
            self.status_var.set(f"Generated {total_rows} rows x {total_cols} columns / 已生成 {total_rows} 行 x {total_cols} 列")

            messagebox.showinfo("Success", f"Matrix generated successfully!\n矩阵已成功生成！\n\nTotal: {total_rows} rows")

        except Exception as e:
            messagebox.showerror("Error", f"Error generating matrix:\n{str(e)}")

    def update_preview(self):
        if not hasattr(self, 'matrix') or not self.matrix:
            return

        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Display all rows
        preview_rows = self.matrix

        # Get number of columns
        num_cols = len(self.matrix[0]) if self.matrix else 0

        # Reconfigure treeview columns
        columns = [str(i) for i in range(1, num_cols + 1)]
        self.tree['columns'] = columns
        self.tree.column('#0', width=50, anchor=tk.CENTER)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=70, anchor=tk.CENTER)

        # Add preview rows
        for i, row in enumerate(preview_rows):
            row_num = i + 1
            self.tree.insert('', tk.END, text=str(row_num), values=row)

        # Update preview frame title
        total_rows = len(self.matrix)
        total_cols = len(self.matrix[0]) if self.matrix else 0
        self.preview_frame.config(text=f"预览 ({total_rows} 行 x {total_cols} 列)")

    def copy_to_clipboard(self):
        try:
            if not hasattr(self, 'matrix') or not self.matrix:
                messagebox.showwarning("Warning", "No matrix to copy!\n没有可复制的矩阵！")
                return

            # Use a thread to avoid GUI freeze for large matrices
            def copy_async():
                try:
                    lines = []
                    for row in self.matrix:
                        lines.append('\t'.join(str(cell) for cell in row))
                    clipboard_text = '\n'.join(lines)

                    self.root.after(0, lambda: self.root.clipboard_clear())
                    self.root.after(0, lambda: self.root.clipboard_append(clipboard_text))

                    self.root.after(0, lambda: self.status_var.set(f"Copied {len(self.matrix)} rows to clipboard"))
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"Copied to clipboard!\n已复制到剪贴板！\n\nTotal: {len(self.matrix)} rows"))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error copying:\n{str(e)}"))

            import threading
            threading.Thread(target=copy_async, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Error", f"Error copying to clipboard:\n{str(e)}")

    def export_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile="matrix.csv"
            )

            if file_path:
                write_to_csv(file_path, self.matrix)
                self.status_var.set(f"Exported to {file_path} / 已导出至 {file_path}")
                messagebox.showinfo("Success", f"Matrix exported successfully!\n矩阵已成功导出！\n\nPath: {file_path}")

        except Exception as e:
            messagebox.showerror("Error", f"Error exporting CSV:\n{str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = MatrixBuilderApp(root)
    root.mainloop()

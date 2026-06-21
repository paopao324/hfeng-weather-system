import tkinter as tk
from tkinter import ttk, messagebox
from api import WeatherDB

class PersonalCenterWindow(tk.Toplevel):
    def __init__(self, parent, user_id, username):
        super().__init__(parent)
        self.parent = parent
        self.user_id = user_id
        self.username = username
        self.db = WeatherDB()
        self.configure(bg="#F0F8FF")
        # 窗口配置
        self.title("个人中心")
        self.geometry("1000x600")  # 加宽窗口容纳删除按钮
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.iconbitmap("images/icon.ico")

        # 窗口居中
        x = parent.winfo_x() + (parent.winfo_width() - 1000) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
        self.geometry(f"+{x}+{y}")

        # 初始化用户信息
        self.user_info = self.db.get_user_base_info(self.user_id)

        # ========== 页面布局 ==========
        # 标题
        tk.Label(self, text="个人中心", font=("微软雅黑", 18, "bold"),bg="#F0F8FF", fg="#005EA6").pack(pady=15)

        # 个人信息区域
        info_frame = tk.Frame(self,bg="#E6F3FF")
        info_frame.pack(fill="x", padx=30, pady=10)
        tk.Label(info_frame, text=f"登录账号：{self.username}", font=("微软雅黑", 12),bg="#E6F3FF", fg="#2C3E50").grid(row=0, column=0, padx=20)
        tk.Label(info_frame, text=f"当前默认城市：{self.user_info['city']}", font=("微软雅黑", 12),bg="#E6F3FF", fg="#2C3E50").grid(row=0, column=1, padx=20)

        # 修改密码区域
        pwd_frame = tk.Frame(self,bg="#E6F3FF")
        pwd_frame.pack(fill="x", padx=30, pady=10)
        tk.Label(pwd_frame, text="新密码：", font=("微软雅黑", 12),bg="#E6F3FF", fg="#2C3E50").grid(row=0, column=0)
        self.var_new_pwd = tk.StringVar()
        entry_pwd = tk.Entry(pwd_frame, textvariable=self.var_new_pwd, font=("微软雅黑", 12), show="*", width=20,bg="#FFFFFF", fg="#2C3E50")
        entry_pwd.grid(row=0, column=1, padx=10)
        tk.Button(pwd_frame, text="确认修改密码", font=("微软雅黑", 11), bg="#4A90E2", fg="#FFFFFF", command=self.modify_password).grid(row=0, column=2, padx=20)

        #  修改默认城市区域
        city_frame = tk.Frame(self, bg="#E6F3FF")
        city_frame.pack(fill="x", padx=30, pady=10)
        tk.Label(city_frame, text="新默认城市：", font=("微软雅黑", 12),bg="#E6F3FF", fg="#2C3E50").grid(row=0, column=0)
        self.var_new_city = tk.StringVar()
        entry_city = tk.Entry(city_frame, textvariable=self.var_new_city, font=("微软雅黑", 12), width=20,bg="#FFFFFF", fg="#2C3E50")
        entry_city.grid(row=0, column=1, padx=10)
        tk.Button(city_frame, text="确认修改城市", font=("微软雅黑", 11), bg="#4A90E2", fg="#FFFFFF", command=self.modify_default_city).grid(row=0, column=2, padx=20)

        # 历史记录表格（移除筛选框，新增操作列）
        tk.Label(self, text="搜索历史记录", font=("微软雅黑", 14, "bold"),bg="#F0F8FF", fg="#005EA6").pack(pady=5)
        self.record_tree = ttk.Treeview(
            self,
            columns=("city", "temp", "weather", "wind", "humidity", "time", "operate"),  # 新增operate列放删除按钮
            show="headings",
            height=12,
             style="Record.Treeview"
        )
        # 表格样式
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Record.Treeview.Heading",font=("微软雅黑", 15, "bold"),background="#5B9BD5", foreground="#FFFFFF",padding=(8, 8))
        self.style.configure("Record.Treeview", font=("微软雅黑", 14), background="#FFFFFF", foreground="#2C3E50", rowheight=30)
        self.style.map(
            "Record.Treeview",
            selectbackground="#D0E7FF",
            selectforeground="#000000"
        )
        # 表格列配置（调整宽度，新增操作列）
        self.record_tree.heading("city", text="搜索城市")
        self.record_tree.heading("temp", text="温度(℃)")
        self.record_tree.heading("weather", text="天气状况")
        self.record_tree.heading("wind", text="风向风力")
        self.record_tree.heading("humidity", text="湿度(%)")
        self.record_tree.heading("time", text="搜索时间")
        self.record_tree.heading("operate", text="操作")

        self.record_tree.column("city", width=100, anchor="center")
        self.record_tree.column("temp", width=80, anchor="center")
        self.record_tree.column("weather", width=100, anchor="center")
        self.record_tree.column("wind", width=120, anchor="center")
        self.record_tree.column("humidity", width=80, anchor="center")
        self.record_tree.column("time", width=160, anchor="center")
        self.record_tree.column("operate", width=100, anchor="center")

        self.record_tree.pack(fill="both", expand=True, padx=30, pady=5)

        # 返回按钮
        tk.Button(self, text="返回主页面", font=("微软雅黑", 12),bg="#4A90E2", fg="#FFFFFF", command=self.close_window).pack(pady=15)

        # 初始加载当前用户所有记录
        self.load_all_records()

    # ========== 功能方法 ==========
    def modify_password(self):
        """修改密码"""
        new_pwd = self.var_new_pwd.get().strip()
        if not new_pwd:
            messagebox.showwarning("提示", "密码不能为空！")
            return
        res = self.db.update_user_password(self.user_id, new_pwd)
        if res:
            messagebox.showinfo("成功", "密码修改完成！")
            self.var_new_pwd.set("")
        else:
            messagebox.showerror("失败", "密码修改失败，请重试！")

    def modify_default_city(self):
        """修改默认城市"""
        new_city = self.var_new_city.get().strip()
        if not new_city:
            messagebox.showwarning("提示", "城市名称不能为空！")
            return
        res = self.db.update_user_city(self.user_id, new_city)
        if res:
            messagebox.showinfo("成功", "默认城市修改完成！")
            self.var_new_city.set("")
            self.user_info = self.db.get_user_base_info(self.user_id)
            self.destroy()
            PersonalCenterWindow(self.parent, self.user_id, self.username)
        else:
            messagebox.showerror("失败", "城市修改失败，请重试！")

    def load_all_records(self):
        """加载当前用户所有搜索记录（无筛选）"""
        # 清空旧数据
        for item in self.record_tree.get_children():
            self.record_tree.delete(item)

        # 查询当前用户所有记录（仅自己的）
        records = self.db.get_all_search_records(self.user_id)
        if not records:
            messagebox.showinfo("提示", "你暂无任何搜索记录！")
            return

        # 填充表格 + 每行加删除按钮
        for row in records:
            record_id = row["id"]  # 现在能正确取到 id 了
            # 插入表格行
            item = self.record_tree.insert("", "end", values=(
                row["search_city"],
                row["temp"],
                row["weather"],
                row["wind"],
                row["humidity"],
                row["create_time"],
                ""  # 操作列占位
            ))
            # 直接在 command 里绑定参数，避免 bind Map 事件
            btn_delete = tk.Button(
                self.record_tree,
                text="删除",
                font=("微软雅黑", 10),
                bg="#ff4444",
                fg="white",
                width=6,
                command=lambda rid=record_id, iid=item: self.delete_single_record(rid, iid)
            )
            # 用 after 延迟放置按钮，确保单元格已渲染
            self.record_tree.after(10, lambda b=btn_delete, i=item: self.place_button(b, i))

    def place_button(self, button, item):
        """将按钮放置到指定行的操作列"""
        try:
            x, y, width, height = self.record_tree.bbox(item, "operate")
            button.place(x=x + 5, y=y + 2, width=width - 10, height=height - 4)
        except Exception:
            pass  # 忽略布局异常

    def delete_single_record(self, record_id, item_id):
        """删除单条记录"""
        # 二次确认
        if not messagebox.askyesno("确认", "是否删除这条搜索记录？"):
            return
        # 调用API删除（校验用户归属）
        res = self.db.delete_search_record(record_id, self.user_id)
        if res:
            # 删除表格行
            self.record_tree.delete(item_id)
            messagebox.showinfo("成功", "记录删除完成！")
            # 刷新表格（可选，防止残留）
            self.load_all_records()
        else:
            messagebox.showerror("失败", "记录删除失败（可能已被删除或无权限）！")

    def close_window(self):
        """关闭个人中心，返回主页面"""
        self.destroy()

    def destroy(self):
        """窗口销毁时关闭数据库连接"""
        try:
            # 先判断连接是否已关闭，避免重复关闭
            if hasattr(self.db, 'conn') and self.db.conn and not self.db.conn.closed:
                self.db.close()
        except:
            pass
        super().destroy()
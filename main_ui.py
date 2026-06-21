import tkinter as tk
from tkinter import ttk, messagebox
from api import WeatherDB, HeFengAPI
from datetime import datetime
from forecast_ui import ForecastWindow
from PIL import Image, ImageTk
import os
from personal_center import PersonalCenterWindow
class MainWindow(tk.Tk):
    def __init__(self, username, api=None): 
        super().__init__()
        self.username = username
        self.login_user=username
        self.api = api or HeFengAPI()
        #全局设置Combobox下拉列表字体
        from tkinter.font import Font
        # 定义统一字体：微软雅黑 14号
        combo_font = Font(family="微软雅黑", size=14)
        # 强制下拉列表(Listbox)字体
        self.option_add("*TCombobox*Listbox.font", combo_font)
        self.option_add("*TCombobox*Listbox.height", 12)
        self.title("“朝夕气象”天气预报管理系统")
        self.geometry("1200x800")
        self.resizable(True, True)
        self.iconbitmap("images/icon.ico")
        self.configure(bg="#F0F8FF")
        # 分页参数
        self.city_var = tk.StringVar()
        self.city_var.set("请输入/选择城市...")
        self.current_page = 1
        self.page_size = 10
        self.total_cities = 0 #调用方法
        self.total_pages = 0 #页数

        # 实例化数据库和API
        self.db = WeatherDB()
        
        # 用户id
        self.user_id = self.db.get_user_id_by_name(self.login_user)
        # 偏好城市
        self.history_cities = self.db.get_selected_records(self.user_id)
        self.user_city = self.db.get_user_city(self.user_id)
        
        # 获取当地天气
        try:
            location_id = self.db.get_location_id_by_name(self.user_city)
            weather_res = self.api.get_now_weather(location_id)
            if weather_res["success"]:
                self.weather_text = weather_res["data"]["text"]
            else:
                self.weather_text = "未知"
        except:
            self.weather_text = "未知"
        self.style = ttk.Style(self)
        self.style.theme_use("clam")  
        # 先定义样式，再创建组件
        self.style.configure("Transparent.TCombobox", 
                    font=("微软雅黑", 14, "bold"),
                    background='#E6F3FF',
                    fieldbackground='#FFFFFF',
                    foreground='#2C3E50',
                    padding=(12, 10))
        self.style.configure("Transparent.Treeview", 
                    font=("微软雅黑", 14),
                    background='#FFFFFF',
                    foreground='#2C3E50',
                    fieldbackground='#FFFFFF',
                    rowheight=30)
        self.style.configure("Transparent.Treeview.Heading", 
                    font=("微软雅黑", 14, "bold"),
                    background='#5B9BD5',
                    foreground='#FFFFFF',
                    padding=(5, 5))
        self.style.configure("TCombobox.Listbox",
                    font=("微软雅黑", 14),
                    rowheight=30)
        self.style.configure(
            "TCombobox",
            font=("微软雅黑", 14)
        )
        self.style.map(
            "Transparent.Treeview.Heading",
            foreground=[('!disabled', '#FFFFFF')],
            background=[('!disabled', '#5B9BD5')]
        )
            
        # 主面板
        self.main_panel = tk.Frame(self, relief=tk.RAISED, borderwidth=2,bg="#E6F3FF")
        self.main_panel.pack(fill="both", expand=True, padx=10, pady=10)
        # 配置主面板的网格权重，让组件自适应窗口大小
        self.main_panel.grid_rowconfigure(2, weight=1)  # 表格区域自适应高度
        self.main_panel.grid_columnconfigure(0, weight=1)  # 列自适应宽度
        
        # ------------------ 顶部区域（标题+时间+退出） ------------------
        # 系统标题
        self.label_title = tk.Label(
            self.main_panel, 
            text="“朝夕气象”天气预报管理系统", 
            font=("微软雅黑", 20, "bold"),
            bg="#E6F3FF", fg="#005EA6"
        )
        self.label_title.grid(row=0, column=0, sticky="w", padx=20, pady=10)

        # 当前时间
        self.label_time = tk.Label(self.main_panel, text="", font=("微软雅黑", 12),bg="#E6F3FF", fg="#2C3E50")
        self.label_time.grid(row=0, column=0, sticky="e", padx=220, pady=10)
        self.update_time()  # 启动时间更新
        # 功能按钮统一样式
        btn_style = {"bg": "#4A90E2", "fg": "#FFFFFF", "font": ("微软雅黑", 11), "relief": tk.RAISED}
        # 个人中心按钮
        self.btn_personal = tk.Button(
            self.main_panel,
            text="个人中心",
            **btn_style,
            command=self.open_personal_center

        )
        self.btn_personal.grid(row=0, column=0, sticky="e", padx=110, pady=10)
        # 退出按钮
        self.btn_exit = tk.Button(
            self.main_panel, 
            text="退出",
            **btn_style,
            command=self.do_exit,

        )
        self.btn_exit.grid(row=0, column=0, sticky="e", padx=30, pady=10)

        # ------------------ 搜索区域 ------------------
    
        self.label_location = tk.Label(
            self.main_panel,
            text=f"📍 当前所在城市：{self.user_city}",
            font=("微软雅黑", 13, "bold"),
            bg="#E6F3FF", fg="#005EA6"
        )
        self.label_location.grid(row=1, column=0, sticky="w", padx=20, pady=5)
        
        # 搜索下拉框
        self.combo_search = ttk.Combobox(
            self.main_panel,
            font=("微软雅黑", 14),
            textvariable=self.city_var,
            values=self.history_cities,  # 绑定历史记录
            style="Transparent.TCombobox",
            width=28 
        )
        self.combo_search.grid(row=1, column=0, sticky="e", padx=140, pady=5)
        # 默认提示
        self.placeholder = "请输入/选择城市..."
        # 初始加载占位文本，字体置灰、缩小
        self.combo_search.set(self.placeholder)
        self.combo_search.config(foreground="#999999")

        # 绑定焦点事件：点击输入框（清除占位）、离开输入框（恢复占位）
        self.combo_search.bind("<FocusIn>", self.clear_placeholder)
        self.combo_search.bind("<FocusOut>", self.restore_placeholder)
        # 查询按钮
        self.btn_search = tk.Button(
            self.main_panel, 
            text="查询", 
            font=("微软雅黑", 14),
            width=8,
            bg="#4A90E2", fg="#FFFFFF",
            command=self.do_search
        )
        self.btn_search.grid(row=1, column=0, sticky="e", padx=20, pady=5)

        # ------------------ 主体区域（城市天气表格） ------------------
        # 列表标题
        self.label_list_title = tk.Label(
            self.main_panel, 
            text="城市天气列表", 
            font=("微软雅黑", 25,"bold"),
            bg="#E6F3FF", fg="#005EA6"
        )

        # 表格字体
        self.label_list_title.grid(row=2, column=0, pady=10)
        self.tree = ttk.Treeview(
            self.main_panel,
            columns=("id", "city", "temp", "weather", "wind", "humidity"),
            show="headings",
            height=10,
            style="Transparent.Treeview"
        )
        # 列定义
        self.tree.heading("id", text="序号")
        self.tree.heading("city", text="城市名称")
        self.tree.heading("temp", text="温度(℃)")
        self.tree.heading("weather", text="天气状况")
        self.tree.heading("wind", text="风向风力")
        self.tree.heading("humidity", text="湿度(%)")
        # 列宽
        self.tree.column("id", width=80, anchor="center")
        self.tree.column("city", width=120, anchor="center")
        self.tree.column("temp", width=100, anchor="center")
        self.tree.column("weather", width=120, anchor="center")
        self.tree.column("wind", width=140, anchor="center")
        self.tree.column("humidity", width=100, anchor="center")
        # 表格布局（填充整个行）
        self.tree.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
        # 绑定双击事件
        self.tree.bind("<Double-1>",self.show_7d_weather)

        # ------------------ 分页区域 ------------------
        # 当前页信息
        self.label_page_info = tk.Label(
            self.main_panel, 
            text="当前页", 
            font=("微软雅黑", 14),
            bg="#E6F3FF", fg="#2C3E50"
        )
        self.label_page_info.grid(row=4, column=0, sticky="w", padx=200, pady=10)

        # 当前页/总页数
        self.label_page_count = tk.Label(
            self.main_panel, 
            text=f"{self.current_page}/{self.total_pages}", 
            font=("微软雅黑", 14),
            bg="#E6F3FF", fg="#005EA6"
        )
        self.label_page_count.grid(row=4, column=0, sticky="w", padx=280, pady=10)
        # 上一页、下一页按钮（气象主题配色）
        page_btn = {"bg": "#4A90E2", "fg": "#FFFFFF", "font": ("微软雅黑", 12)}
        # 上一页按钮
        self.btn_prev = tk.Button(
            self.main_panel,
            text="上一页",
            **page_btn,
            command=self.prev_page

        )
        # 布局 左对齐
        self.btn_prev.grid(row=4, column=0, sticky="w", padx=400, pady=10)

        # 下一页按钮
        self.btn_next = tk.Button(
            self.main_panel,
            text="下一页",
            **page_btn,
            command=self.next_page

        )
        # 布局上一页右侧
        self.btn_next.grid(row=4, column=0, sticky="w", padx=480, pady=10)
        # 跳转到xxx页
        self.label_jump = tk.Label(
            self.main_panel, 
            text="跳转到", 
            font=("微软雅黑", 14),
            bg="#E6F3FF", fg="#2C3E50"
        )
        self.label_jump.grid(row=4, column=0, sticky="e", padx=180, pady=10)

        self.entry_jump = tk.Entry(
            self.main_panel, 
            font=("微软雅黑", 14), 
            width=5,
            bg="#E6F3FF", fg="#2C3E50"
        )
        self.entry_jump.grid(row=4, column=0, sticky="e", padx=110, pady=10)

        self.btn_jump = tk.Button(
            self.main_panel, 
            text="页", 
            font=("微软雅黑", 14), 
            command=self.do_jump,
            bg="#4A90E2", fg="#FFFFFF"
        )
        self.btn_jump.grid(row=4, column=0, sticky="e", padx=60, pady=10)

        # 初始加载第一页数据
        self.load_page_data()
        self.main_panel.lift()

    # ===================== 功能方法 =====================

    # 动态更新当前时间
    def update_time(self):
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.label_time.config(text=f"现在的时间：{now}")
        self.after(1000, self.update_time)  # 每秒刷新一次
    # 双击表格查看仅七天天气
    def show_7d_weather(self, event):
        selectd_item = self.tree.focus()
        if not selectd_item:
            return
        row_data = self.tree.item(selectd_item, "values")
        city_name = row_data[1]
        location_id = self.db.get_location_id_by_name(city_name)
        forecast_res = self.api.get_7d_forecast(location_id)
        if not forecast_res["success"]:
            messagebox.showerror("接口异常", f"获取7天预报失败:{forecast_res['error']}")
            return
        forecast_window = ForecastWindow(self, city_name, location_id)
    
    # 查询当前城市的天气
    def load_page_data(self):
        # 清空旧数据
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 获取分页数据
        cities = self.db.get_page_city(self.current_page, self.page_size)
        self.total_cities = self.db.get_total_city()
        self.total_pages = (self.total_cities + self.page_size - 1) // self.page_size

        # 填充表格（修复缩进错误）
        for city in cities:
            # 走缓存
            res = self.api.get_now_weather(city["location_id"])
            if res["success"]:
                weather = res["data"]
                self.tree.insert("", "end", values=(
                    city["id"],
                    city["city_name"],
                    weather["temp"],
                    weather["text"],
                    f"{weather['windDir']} {weather['windScale']}级",
                    weather["humidity"]
                ))
            else:
                self.tree.insert("", "end", values=(city["id"], city["city_name"], "获取失败", "获取失败", "获取失败", "获取失败"))

        # 更新分页信息
        self.label_page_count.config(text=f"{self.current_page}/{self.total_pages}")
        self.entry_jump.delete(0, tk.END)
        if self.current_page <= 1:
            self.btn_prev.config(state=tk.DISABLED,bg="#B0C4DE")
        else:
            self.btn_prev.config(state=tk.NORMAL,bg="#4A90E2")

        if self.current_page >= self.total_pages:
            self.btn_next.config(state=tk.DISABLED,bg="#B0C4DE")
        else:
            self.btn_next.config(state=tk.NORMAL, bg="#4A90E2")

    def do_search(self):
        """搜索城市"""
        # 获取搜索框文字去除空格
        keyword = self.combo_search.get().strip()

        # 判断内容是否为空
        if not keyword:
            messagebox.showwarning("提示", "搜索内容不能为空，请输入城市名称！")
            self.load_page_data()  # 空搜索重置为分页
            return

        # 清空旧数据
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 搜索城市
        cities = self.db.search_city_by_name(keyword)
        if not cities:
            messagebox.showinfo("提示", "未找到匹配的城市！")
            # 无匹配城市时，仍记录搜索记录（天气字段为空）
            create_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.db.insert_search_record(
                self.user_id, self.login_user, keyword, create_time,
                temp="无", weather="无", wind="无", humidity="无"
            )
            self.load_page_data()
            return

        # 有匹配城市时，获取天气并记录
        create_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 取第一个匹配城市的天气（若需批量可循环）
        first_city = cities[0]
        res = self.api.get_now_weather(first_city["location_id"])
        if res["success"]:
            weather_data = res["data"]
            temp = weather_data["temp"]
            weather = weather_data["text"]
            wind = f"{weather_data['windDir']} {weather_data['windScale']}级"
            humidity = weather_data["humidity"]
        else:
            temp = "获取失败"
            weather = "获取失败"
            wind = "获取失败"
            humidity = "获取失败"

        # 插入搜索记录（含天气信息）
        self.db.insert_search_record(
            self.user_id, self.login_user, keyword, create_time,
            temp=temp, weather=weather, wind=wind, humidity=humidity
        )

        # 填充搜索结果
        for city in cities:
            res = self.api.get_now_weather(city["location_id"])
            if res["success"]:
                weather = res["data"]
                self.tree.insert("", "end", values=(
                    city["id"],
                    city["city_name"],
                    weather["temp"],
                    weather["text"],
                    f"{weather['windDir']} {weather['windScale']}级",
                    weather["humidity"]
                ))
            else:
                self.tree.insert("", "end",values=(city["id"], city["city_name"], "获取失败", "获取失败", "获取失败", "获取失败"))

    def do_jump(self):
        """跳转到指定页"""
        try:
            target_page = int(self.entry_jump.get().strip())
            if 1 <= target_page <= self.total_pages:
                self.current_page = target_page
                self.load_page_data()
            else:
                messagebox.showwarning("提示", f"请输入1~{self.total_pages}之间的页码！")
        except ValueError:
            messagebox.showwarning("提示", "请输入有效的数字！")

    def prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self.load_page_data()
        else:
            messagebox.showinfo("提示", "已经是第一页了！")

    def next_page(self):
        """下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_page_data()
        else:
            messagebox.showinfo("提示", "已经是最后一页了！")


    def do_exit(self):
        """退出系统"""
        if messagebox.askyesno("确认", "确定要退出系统吗？"):
            self.destroy()
            # 回到登录页
            from login_ui import LoginUI
            LoginUI().mainloop()

    def open_personal_center(self):
        """打开个人中心弹窗"""
        # 传入父窗口、用户ID、用户名
        PersonalCenterWindow(self, self.user_id, self.login_user)

    def clear_placeholder(self, event):
        """获得焦点：清除灰色占位文字，切换为正常黑色字体"""
        current_text = self.combo_search.get().strip()
        # 只有当前是占位文本时，才清空并切换字体
        if current_text == self.placeholder:
            self.combo_search.set("")
            self.combo_search.config(foreground="black")

    def restore_placeholder(self, event):
        """失去焦点：如果内容为空，恢复灰色占位文字"""
        current_text = self.combo_search.get().strip()
        if not current_text:
            self.combo_search.set(self.placeholder)
            self.combo_search.config(foreground="#999999")
    #搭建个人中心


    def destroy(self):
        """窗口关闭时确保数据库连接关闭"""
        self.db.close()
        super().destroy()


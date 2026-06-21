import tkinter as tk
from tkinter import ttk, messagebox
from api import HeFengAPI
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
plt.rcParams["font.family"] = ["SimHei"]
class ForecastWindow(tk.Toplevel):
    def __init__(self, parent, city_name, location_id):
        super().__init__(parent)

        # 窗口基础配置
        self.parent = parent
        self.city_name = city_name
        self.location_id = location_id
        self.title(f"{city_name} - 近7天天气预报")
        self.geometry("850x500")
        self.resizable(False, False)
        self.iconbitmap("images/icon.ico")
        # 模态窗口：阻塞主窗口
        self.transient(parent)
        self.grab_set()
        self.configure(bg="#F0F8FF")

        # 窗口居中
        x = parent.winfo_x() + (parent.winfo_width() - 850) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 450) // 2
        self.geometry(f"+{x}+{y}")

        # 初始化API
        self.api = HeFengAPI()

        # 页面标题
        tk.Label(self, text=f"{self.city_name} 七日天气预报", font=("微软雅黑", 16, "bold"),bg="#F0F8FF", fg="#005EA6").pack(pady=15)
        # 先定义样式
        self.style = ttk.Style()
        self.style.configure("Forecast.Treeview.Heading", background="#5B9BD5", foreground="#FFFFFF")
        self.style.configure("Forecast.Treeview", background="#FFFFFF", foreground="#2C3E50", rowheight=30)

        # 只创建一次Treeview，绑定样式
        self.tree = ttk.Treeview(
            self,
            columns=("date", "day_weather", "night_weather", "temp_low", "temp_high", "wind"),
            show="headings",
            height=7
        )

        # 表格列设置
        self.tree.heading("date", text="日期")
        self.tree.heading("day_weather", text="白天天气")
        self.tree.heading("night_weather", text="夜间天气")
        self.tree.heading("temp_low", text="最低温(℃)")
        self.tree.heading("temp_high", text="最高温(℃)")
        self.tree.heading("wind", text="风向风力")

        self.tree.column("date", width=120, anchor="center")
        self.tree.column("day_weather", width=140, anchor="center")
        self.tree.column("night_weather", width=140, anchor="center")
        self.tree.column("temp_low", width=120, anchor="center")
        self.tree.column("temp_high", width=120, anchor="center")
        self.tree.column("wind", width=160, anchor="center")

        self.tree.pack(fill="x", expand=True, padx=20,pady=5)
        #
        self.chart_frame = tk.Frame(self, height=120,bg="#F0F8FF")
        self.chart_frame.pack(fill="x", expand=True, padx=20, pady=5)

        # 关闭按钮
        tk.Button(self, text="关闭窗口", font=("微软雅黑", 11),bg="#4A90E2", fg="#FFFFFF", command=self.destroy).pack(pady=10)

        # 加载7天预报数据
        self.load_forecast_data()

    def load_forecast_data(self):
        """加载7天预报数据"""
        res = self.api.get_7d_forecast(self.location_id)
        if not res["success"]:
            messagebox.showerror("数据错误", f"获取天气失败：{res['error']}")
            self.destroy()
            return

        # 填充表格
        dates = []  # 日期列表
        temp_min_list = []  # 最低温列表
        temp_max_list = []  # 最高温列表
        for day in res["forecast_list"]:
            self.tree.insert("", "end", values=(
                day["fxDate"],
                day["textDay"],
                day["textNight"],
                day["tempMin"],
                day["tempMax"],
                f"{day['windDirDay']} {day['windScaleDay']}级"
            ))
            # 收集绘图数据
            dates.append(day["fxDate"])
            temp_min_list.append(int(day["tempMin"]))
            temp_max_list.append(int(day["tempMax"]))

        # 绘制折线图
        self.draw_temp_chart(dates, temp_min_list, temp_max_list)

    def draw_temp_chart(self, dates, temp_min, temp_max):
        # 1. 创建matplotlib图表对象
        fig, ax = plt.subplots(figsize=(6,1.8), dpi=100)

        # 2. 绘制折线
        ax.plot(dates, temp_max, marker="o", color="#FF6B6B", label="最高温", linewidth=1.5)
        ax.plot(dates, temp_min, marker="s", color="#4ECDC4", label="最低温", linewidth=1.5)

        # 3. 图表样式美化
        ax.set_title(f"{self.city_name} 7天气温趋势", fontsize=10, fontweight="bold", pad=5)
        ax.set_xlabel("日期", fontsize=10)
        ax.set_ylabel("气温 (℃)", fontsize=10)
        ax.legend(loc="upper right", fontsize=9)
        ax.grid(True, linestyle="--", alpha=0.5)  # 网格线
        ax.tick_params(axis="x", rotation=30,labelsize=7, pad=2)  # 日期标签旋转30度，避免重叠
        #调整图表内边距，让内容不被截断
        plt.subplots_adjust(left=0.08, right=0.95, top=0.85, bottom=0.25)
        # 4. 适配tkinter画布
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        plt.close(fig)

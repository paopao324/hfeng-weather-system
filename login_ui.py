import tkinter as tk
from tkinter import messagebox
from api import WeatherDB
from main_ui import MainWindow
from api import HeFengAPI
import time
class LoginUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.api = HeFengAPI()
        # self.api.preload_cities_by_size(10)
        self.api.preload_all_cache()   
        self.title("天气预报系统 - 登录")
        width = self.winfo_screenwidth() / 2 - 200
        height = self.winfo_screenheight() / 2 - 150
        self.geometry(f'400x300+{int(width)}+{int(height)}')
        self.resizable(False, False)
        self.configure(bg="#F0F8FF")
        self.iconbitmap("images/icon.ico")
        tk.Label(self, text="用户名", font=("微软雅黑", 12),bg="#F0F8FF", fg="#2C3E50").place(x=70, y=60)
        tk.Label(self, text="密  码", font=("微软雅黑", 12),bg="#F0F8FF", fg="#2C3E50").place(x=70, y=110)
        self.var_user = tk.StringVar()
        self.var_pwd = tk.StringVar()
        self.entry_user = tk.Entry(self, textvariable=self.var_user, font=("微软雅黑", 12), width=22,bg="#FFFFFF", fg="#2C3E50")
        self.entry_user.place(x=140, y=60)

        self.entry_pwd = tk.Entry(self, textvariable=self.var_pwd, font=("微软雅黑", 12), width=22, show="*",bg="#FFFFFF", fg="#2C3E50")
        self.entry_pwd.place(x=140, y=110)

        tk.Button(self, text="登 录", font=("微软雅黑", 12,"bold"), width=10, bg="#4A90E2", fg="#FFFFFF",command=self.do_login).place(x=150, y=170)
    def do_login(self):
        """登录逻辑，调用 db_api 中的数据库方法"""
        username = self.var_user.get().strip()
        pwd = self.var_pwd.get().strip()

        if not username or not pwd:
            messagebox.showwarning("提示", "用户名和密码不能为空！")
            return

        db = WeatherDB()
        if db.check_user(username, pwd):
            messagebox.showinfo("成功", "登陆成功，欢迎进入“朝夕气象”天气预报管理系统！")
            db.close()
            self.destroy()
            # 传入已缓存的 api 实例
            MainWindow(username, self.api).mainloop()
        else:
            messagebox.showerror("错误", "用户名或密码错误")
            db.close()

app = LoginUI()
app.mainloop()
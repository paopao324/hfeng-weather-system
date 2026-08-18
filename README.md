# 朝夕气象 - 天气预报管理系统

## 项目简介

"朝夕气象"是一个基于Python Tkinter开发的桌面端天气预报管理系统，同时提供RESTful API接口支持。项目集成了和风天气API，支持城市搜索、实时天气查询、7天天气预报、用户个人中心管理、搜索历史记录等功能。

## 功能特性

✨ **核心功能**
- 🔐 用户登录系统，支持密码修改
- 🌍 全国城市天气预报查询，支持模糊搜索
- 🌡️ 实时天气展示（温度、湿度、风向风力、天气状况）
- 📅 7天天气预报，附带温度折线图可视化
- 👤 个人中心，支持修改默认城市
- 📜 搜索历史记录管理，支持单条删除
- 📖 分页展示城市列表，支持页码跳转
- ⚡ 内存缓存机制，加速天气查询
- 🚀 提供完整的RESTful API接口

## 技术栈

- **后端框架：** Python + Flask
- **桌面GUI：** Tkinter + ttk
- **数据库：** MySQL + PyMySQL
- **天气API：** 和风天气开发平台
- **并发处理：** 多线程后台预加载缓存
- **数据可视化：** Matplotlib（7天温度折线图）

## 项目结构

```
hfeng-weather-system/
├── api.py              # 数据库操作类 + 和风天气API封装
├── api_endpoints.py    # Flask RESTful API接口层
├── login_ui.py         # 登录界面
├── main_ui.py          # 主窗口界面
├── personal_center.py  # 个人中心窗口
├── forecast_ui.py      # 7天预报窗口（含折线图）
└── requirements.txt    # Python依赖列表
```

## 快速开始

### 1. 环境配置

```bash
# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

在 <mcfile name="api.py" path="c:\Users\zhangyuxin\Desktop\2\hfeng-weather-system\api.py"></mcfile> 中修改数据库连接配置：

```python
class WeatherDB:
    def __init__(self, host="localhost", user="root", password="你的密码", database="weather"):
```

### 3. 配置和风天气API

在 <mcfile name="api.py" path="c:\Users\zhangyuxin\Desktop\2\hfeng-weather-system\api.py"></mcfile> 中填入你的API密钥：

```python
class HeFengAPI:
    def __init__(self, api_key="你的和风天气APIKey"):
```

### 4. 启动项目

**桌面客户端方式：**
```bash
python login_ui.py
```

**API服务方式：**
```bash
python api_endpoints.py
```
服务启动后访问 `http://127.0.0.1:5000` 即可查看所有API接口文档。

## 项目亮点

1. **缓存优化**：登录时后台预加载热门城市天气缓存，大幅提升响应速度
2. **用户体验**：Tkinter界面深度美化，表格支持自定义样式，操作按钮嵌入表格
3. **权限控制**：删除记录时验证用户归属，确保数据安全
4. **前后端分离**：同时支持桌面客户端和RESTful API，可方便扩展Web端或移动端
5. **代码清晰**：模块化设计，每个功能类职责明确，易于维护

## 运行演示

| 界面 | 功能 |
|------|------|
| 登录页 | 用户认证，后台预加载缓存 |
| 主页 | 城市列表分页、搜索、双击查看7天预报 |
| 个人中心 | 修改密码、修改默认城市、管理搜索历史 |
| 7天预报 | 表格展示 + 温度折线图可视化 |

## 总结

这是一个兼具学习和实用价值的Python桌面应用项目，涵盖了**GUI开发**、**数据库操作**、**第三方API调用**、**并发编程**、**RESTful API开发**等多个知识点，非常适合学习Python桌面应用开发。同时提供完整的HTTP接口，可作为后端服务供其他客户端调用。

---

> 如果你也对天气预报开发感兴趣，欢迎Star⭐交流！

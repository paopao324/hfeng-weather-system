# api_endpoints.py
# Flask 接口层 - 将 WeatherDB 和 HeFengAPI 的方法暴露为 HTTP API
# 启动方式：python api_endpoints.py
# 服务地址：http://127.0.0.1:5000

from flask import Flask, request, jsonify
from api import WeatherDB, HeFengAPI
import threading

app = Flask(__name__)

# ===== 初始化数据库和API实例 =====
db = WeatherDB()
api = HeFengAPI()

# ===== 启动时后台预加载缓存 =====
def start_preload():
    """启动后台预加载线程"""
    def task():
        print("[预加载] 开始加载城市天气缓存...")
        api.preload_all_cache()
        # 也可以选择只预加载前10个城市，更快
        # api.preload_cities_by_size(10)
    threading.Thread(target=task, daemon=True).start()

# Flask 启动时自动预加载
start_preload()


# ============================================================
#  1. 用户登录验证
#  GET /api/login?username=xxx&password=xxx
# ============================================================
@app.route("/api/login", methods=["GET"])
def api_login():
    username = request.args.get("username", "").strip()
    password = request.args.get("password", "").strip()
    if not username or not password:
        return jsonify({"success": False, "msg": "用户名和密码不能为空"})
    result = db.check_user(username, password)
    return jsonify({"success": result, "msg": "登录成功" if result else "用户名或密码错误"})


# ============================================================
#  2. 获取当前城市天气（按 location_id）
#  GET /api/weather/now?location_id=101010100
# ============================================================
@app.route("/api/weather/now", methods=["GET"])
def api_weather_now():
    location_id = request.args.get("location_id", "")
    if not location_id:
        return jsonify({"success": False, "msg": "缺少 location_id 参数"})
    result = api.get_now_weather(location_id)
    return jsonify(result)


# ============================================================
#  3. 获取当前城市天气（按城市名，自动转换）
#  GET /api/weather/by_city?city=武汉
# ============================================================
@app.route("/api/weather/by_city", methods=["GET"])
def api_weather_by_city():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"success": False, "msg": "缺少 city 参数"})
    location_id = db.get_location_id_by_name(city)
    if not location_id:
        return jsonify({"success": False, "msg": f"未找到城市：{city}"})
    result = api.get_now_weather(location_id)
    return jsonify({"success": result["success"], "city": city, "data": result.get("data")})


# ============================================================
#  4. 获取7天预报（按 location_id）
#  GET /api/weather/7d?location_id=101010100
# ============================================================
@app.route("/api/weather/7d", methods=["GET"])
def api_weather_7d():
    location_id = request.args.get("location_id", "")
    if not location_id:
        return jsonify({"success": False, "msg": "缺少 location_id 参数"})
    result = api.get_7d_forecast(location_id)
    return jsonify(result)


# ============================================================
#  5. 获取7天预报（按城市名）
#  GET /api/weather/7d/by_city?city=武汉
# ============================================================
@app.route("/api/weather/7d/by_city", methods=["GET"])
def api_weather_7d_by_city():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"success": False, "msg": "缺少 city 参数"})
    location_id = db.get_location_id_by_name(city)
    if not location_id:
        return jsonify({"success": False, "msg": f"未找到城市：{city}"})
    result = api.get_7d_forecast(location_id)
    return jsonify({"success": result["success"], "city": city, **result})


# ============================================================
#  6. 分页获取城市列表
#  GET /api/cities?page=1&size=10
# ============================================================
@app.route("/api/cities", methods=["GET"])
def api_cities():
    page = int(request.args.get("page", 1))
    size = int(request.args.get("size", 10))
    if page < 1:
        page = 1
    if size < 1 or size > 50:
        size = 10
    cities = db.get_page_city(page, size)
    total = db.get_total_city()
    total_pages = (total + size - 1) // size
    # 为每个城市附加实时天气（走缓存）
    result_list = []
    for city in cities:
        weather_res = api.get_now_weather(city["location_id"])
        row = {
            "id": city["id"],
            "city_name": city["city_name"],
            "location_id": city["location_id"]
        }
        if weather_res["success"]:
            row["temp"] = weather_res["data"]["temp"]
            row["weather"] = weather_res["data"]["text"]
            row["wind"] = f"{weather_res['data']['windDir']} {weather_res['data']['windScale']}级"
            row["humidity"] = weather_res["data"]["humidity"]
        else:
            row["temp"] = row["weather"] = row["wind"] = row["humidity"] = "获取失败"
        result_list.append(row)
    return jsonify({
        "success": True,
        "page": page,
        "size": size,
        "total": total,
        "total_pages": total_pages,
        "list": result_list
    })


# ============================================================
#  7. 搜索城市（模糊匹配）
#  GET /api/cities/search?keyword=武汉
# ============================================================
@app.route("/api/cities/search", methods=["GET"])
def api_search_city():
    keyword = request.args.get("keyword", "").strip()
    if not keyword:
        return jsonify({"success": False, "msg": "缺少 keyword 参数"})
    cities = db.search_city_by_name(keyword)
    result_list = []
    for city in cities:
        weather_res = api.get_now_weather(city["location_id"])
        row = {
            "id": city["id"],
            "city_name": city["city_name"],
            "location_id": city["location_id"]
        }
        if weather_res["success"]:
            row["temp"] = weather_res["data"]["temp"]
            row["weather"] = weather_res["data"]["text"]
            row["wind"] = f"{weather_res['data']['windDir']} {weather_res['data']['windScale']}级"
            row["humidity"] = weather_res["data"]["humidity"]
        else:
            row["temp"] = row["weather"] = row["wind"] = row["humidity"] = "获取失败"
        result_list.append(row)
    return jsonify({"success": True, "list": result_list, "count": len(result_list)})


# ============================================================
#  8. 获取用户基本信息
#  GET /api/user/info?user_id=xxx
# ============================================================
@app.route("/api/user/info", methods=["GET"])
def api_user_info():
    user_id = request.args.get("user_id", "")
    if not user_id:
        return jsonify({"success": False, "msg": "缺少 user_id 参数"})
    # 注意：user_id 在数据库中可能是字符串(UUID)或数字，保持原样
    info = db.get_user_base_info(user_id)
    if info:
        return jsonify({"success": True, "user_name": info["user_name"], "city": info["city"]})
    return jsonify({"success": False, "msg": "用户不存在"})


# ============================================================
#  9. 修改用户密码
#  GET /api/user/update_password?user_id=xxx&new_pwd=123456
# ============================================================
@app.route("/api/user/update_password", methods=["GET"])
def api_update_password():
    user_id = request.args.get("user_id", "")
    new_pwd = request.args.get("new_pwd", "").strip()
    if not user_id or not new_pwd:
        return jsonify({"success": False, "msg": "缺少 user_id 或 new_pwd 参数"})
    result = db.update_user_password(user_id, new_pwd)
    return jsonify({"success": result, "msg": "密码修改成功" if result else "密码修改失败"})


# ============================================================
#  10. 修改用户默认城市
#  GET /api/user/update_city?user_id=xxx&city=上海
# ============================================================
@app.route("/api/user/update_city", methods=["GET"])
def api_update_city():
    user_id = request.args.get("user_id", "")
    city = request.args.get("city", "").strip()
    if not user_id or not city:
        return jsonify({"success": False, "msg": "缺少 user_id 或 city 参数"})
    result = db.update_user_city(user_id, city)
    return jsonify({"success": result, "msg": "默认城市修改成功" if result else "默认城市修改失败"})


# ============================================================
#  11. 获取用户搜索历史（全部）
#  GET /api/records?user_id=xxx
# ============================================================
@app.route("/api/records", methods=["GET"])
def api_records():
    user_id = request.args.get("user_id", "")
    if not user_id:
        return jsonify({"success": False, "msg": "缺少 user_id 参数"})
    records = db.get_all_search_records(user_id)
    return jsonify({"success": True, "list": records, "count": len(records)})


# ============================================================
#  12. 获取用户最近搜索城市（用于下拉推荐）
#  GET /api/records/recent?user_id=xxx
# ============================================================
@app.route("/api/records/recent", methods=["GET"])
def api_recent_cities():
    user_id = request.args.get("user_id", "")
    if not user_id:
        return jsonify({"success": False, "msg": "缺少 user_id 参数"})
    cities = db.get_selected_records(user_id)
    return jsonify({"success": True, "recent_cities": cities})


# ============================================================
#  13. 删除单条搜索记录
#  GET /api/records/delete?record_id=xxx&user_id=xxx
# ============================================================
@app.route("/api/records/delete", methods=["GET"])
def api_delete_record():
    record_id = request.args.get("record_id", "")
    user_id = request.args.get("user_id", "")
    if not record_id or not user_id:
        return jsonify({"success": False, "msg": "缺少 record_id 或 user_id 参数"})
    result = db.delete_search_record(record_id, user_id)
    return jsonify({"success": result, "msg": "删除成功" if result else "删除失败（可能无权限或记录已不存在）"})


# ============================================================
#  14. 获取用户ID（按用户名）
#  GET /api/user/id?username=xxx
# ============================================================
@app.route("/api/user/id", methods=["GET"])
def api_user_id():
    username = request.args.get("username", "").strip()
    if not username:
        return jsonify({"success": False, "msg": "缺少 username 参数"})
    user_id = db.get_user_id_by_name(username)
    if user_id:
        return jsonify({"success": True, "user_id": user_id})
    return jsonify({"success": False, "msg": "用户不存在"})


# ============================================================
#  15. 健康检查（验证服务是否正常运行）
#  GET /api/ping
# ============================================================
@app.route("/api/ping", methods=["GET"])
def api_ping():
    return jsonify({"status": "ok", "msg": "朝夕气象 API 服务运行正常"})


# ============================================================
#  16. 根路径，简单提示
#  GET /
# ============================================================
@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "name": "朝夕气象 API 接口服务",
        "version": "1.0",
        "endpoints": [
            "/api/ping",
            "/api/login?username=xxx&password=xxx",
            "/api/weather/now?location_id=xxx",
            "/api/weather/by_city?city=武汉",
            "/api/weather/7d?location_id=xxx",
            "/api/weather/7d/by_city?city=武汉",
            "/api/cities?page=1&size=10",
            "/api/cities/search?keyword=武汉",
            "/api/user/info?user_id=xxx",
            "/api/user/update_password?user_id=xxx&new_pwd=123456",
            "/api/user/update_city?user_id=xxx&city=上海",
            "/api/records?user_id=xxx",
            "/api/records/recent?user_id=xxx",
            "/api/records/delete?record_id=xxx&user_id=xxx",
            "/api/user/id?username=xxx"
        ]
    })


# ============================================================
#  启动服务
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("  朝夕气象 API 服务已启动")
    print("   地址: http://127.0.0.1:5000")
    print("   预加载线程已启动，请稍候缓存生效...")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=False)
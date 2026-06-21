from tkinter import messagebox
import time
import threading
import requests
import pymysql
from pymysql.cursors import DictCursor

# ===== 数据库操作 =====
class WeatherDB:
    def __init__(self, host="localhost", user="root", password="123456", database="weather"):
        self.conn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=DictCursor
        )

    def get_page_city(self, page=1, size=10):
        offset = (page - 1) * size
        sql = """
        SELECT id, city_name, location_id 
        FROM city_location 
        ORDER BY id 
        LIMIT %s OFFSET %s
        """
        with self.conn.cursor() as cur:
            cur.execute(sql, (size, offset))
            return cur.fetchall()

    def check_user(self, username, password):
        sql = "SELECT * FROM user_info WHERE user_name = %s AND password = %s"
        with self.conn.cursor() as cur:
            cur.execute(sql, (username, password))
            return cur.fetchone() is not None

    def get_total_city(self):
        sql = "SELECT COUNT(*) AS total FROM city_location"
        with self.conn.cursor() as cur:
            cur.execute(sql)
            res = cur.fetchone()
            return res["total"] if res else 0

    def search_city_by_name(self, city_name):
        sql = """
        SELECT id, city_name, location_id 
        FROM city_location 
        WHERE city_name LIKE %s
        """
        with self.conn.cursor() as cur:
            cur.execute(sql, (f"%{city_name}%",))
            return cur.fetchall()

    def get_user_id_by_name(self, username):
        sql = "SELECT id FROM user_info WHERE user_name = %s"
        with self.conn.cursor() as cur:
            cur.execute(sql, (username,))
            res = cur.fetchone()
            return res["id"] if res else None

    def insert_search_record(self, user_id, user_name, city, create_time, temp=None, weather=None, wind=None, humidity=None):
        with self.conn.cursor() as cur:
            insert_sql = """
            INSERT INTO search_record (id,user_id, user_name, search_city,create_time,temp, weather, wind, humidity)
            VALUES (UUID(),%s, %s, %s,%s,%s,%s,%s,%s)
            """
            cur.execute(insert_sql, (user_id, user_name, city, create_time, temp, weather, wind, humidity))
            self.conn.commit()

    def get_location_id_by_name(self, city_name):
        with self.conn.cursor() as cur:
            sql = "SELECT location_id FROM city_location WHERE city_name = %s"
            cur.execute(sql, (city_name,))
            res = cur.fetchone()
            return res["location_id"] if res else None

    def get_user_city(self, id):
        sql = "SELECT city FROM user_info WHERE id = %s"
        with self.conn.cursor() as cur:
            cur.execute(sql, (id,))
            res = cur.fetchone()
            return res["city"] if res else "北京"

    def update_user_password(self, user_id, new_pwd):
        sql = "UPDATE user_info SET password = %s WHERE id = %s"
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, (new_pwd, user_id))
                self.conn.commit()
                return True
        except Exception as e:
            self.conn.rollback()
            return False

    def update_user_city(self, user_id, city_name):
        sql = "UPDATE user_info SET city = %s WHERE id = %s"
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, (city_name, user_id))
                self.conn.commit()
                return True
        except Exception as e:
            self.conn.rollback()
            return False

    def get_selected_records(self, user_id):
        sql = '''
        SELECT search_city FROM search_record WHERE user_id = %s GROUP BY search_city ORDER BY MAX(create_time) DESC LIMIT 10
        '''
        with self.conn.cursor() as cur:
            cur.execute(sql, (user_id,))
            res = cur.fetchall()
            return [item["search_city"] for item in res] if res else []

    def get_all_search_records(self, user_id, city_name=None):
        if not user_id:
            return []
        sql = """
        SELECT id,search_city, temp, weather, wind, humidity, create_time
        FROM search_record
        WHERE user_id = %s 
        ORDER BY create_time DESC
        """
        params = (user_id,)
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def get_user_search_cities(self, user_id):
        if not user_id:
            return []
        sql = """
        SELECT search_city 
        FROM search_record 
        WHERE user_id = %s 
        ORDER BY create_time DESC
        """
        with self.conn.cursor() as cur:
            cur.execute(sql, (user_id,))
            rows = cur.fetchall()
            return [row["search_city"] for row in rows]

    def get_user_base_info(self, user_id):
        sql = "SELECT user_name, city FROM user_info WHERE id = %s"
        with self.conn.cursor() as cur:
            cur.execute(sql, (user_id,))
            return cur.fetchone()

    def delete_search_record(self, id, user_id):
        if not id or not user_id:
            return False
        check_sql = "SELECT id FROM search_record WHERE id = %s AND user_id = %s"
        delete_sql = "DELETE FROM search_record WHERE id = %s AND user_id = %s"
        try:
            with self.conn.cursor() as cur:
                cur.execute(check_sql, (id, user_id))
                if not cur.fetchone():
                    return False
                cur.execute(delete_sql, (id, user_id))
                self.conn.commit()
                return True
        except Exception as e:
            self.conn.rollback()
            return False

    def close(self):
        self.conn.close()

# ==================== 天气API（完美无错版） ====================
class HeFengAPI:
    def __init__(self, api_key="471bbd6de8d747f8a9d1c6cae7016027", 
                 api_host="pu2tuqmpkh.re.qweatherapi.com"):
        self.api_key = api_key
        self.base_url = f"https://{api_host}/v7"

        # 缓存
        self.weather_cache = {}
        self.cache_expire = 180
        self.is_cache_ready = False

    # ===================== 登录时预加载所有缓存 =====================
    def preload_all_cache(self):
        def task():
            try:
                db = WeatherDB()
                all_cities = db.get_page_city(page=1, size=100)
                db.close()

                for city in all_cities:
                    lid = city["location_id"]
                    data = self.get_now_weather_no_cache(lid)
                    if data["success"]:
                        self.weather_cache[lid] = {
                            "data": data["data"],
                            "update_time": time.time()
                        }
                self.is_cache_ready = True
                print("缓存预加载完成！")
            except:
                pass

        threading.Thread(target=task, daemon=True).start()

    # ===================== 无缓存请求 =====================
    def get_now_weather_no_cache(self, location_id):
        url = f"{self.base_url}/weather/now"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {"location": location_id}
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=8)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == "200":
                return {"success": True, "data": data["now"]}
            return {"success": False}
        except:
            return {"success": False}

    # ===================== 带缓存读取（主页用） =====================
    def get_now_weather(self, location_id):
        now = time.time()
        if location_id in self.weather_cache:
            cache = self.weather_cache[location_id]
            if now - cache["update_time"] < self.cache_expire:
                return {"success": True, "data": cache["data"]}

        res = self.get_now_weather_no_cache(location_id)
        if res["success"]:
            self.weather_cache[location_id] = {
                "data": res["data"],
                "update_time": now
            }
        return res

    # ===================== 批量查询（缓存自动生效） =====================
    def get_batch_now_weather(self, location_ids):
        results = []
        for lid in location_ids:
            results.append(self.get_now_weather(lid))
        return results

    # ===================== 7天预报 =====================
    def get_7d_forecast(self, location_id, lang="zh", unit="m"):
        url = f"{self.base_url}/weather/7d"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {
            "location": location_id,
            "lang": lang,
            "unit": unit
        }
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == "200":
                return {
                    "success": True,
                    "location_id": location_id,
                    "update_time": data.get("updateTime"),
                    "forecast_list": data.get("daily")
                }
            else:
                return {"success": False, "error": data.get("code")}
        except:
            return {"success": False}
    def preload_cities_by_size(self, size=10):
        """后台线程预加载前 size 个城市的天气缓存"""
        def task():
            try:
                db = WeatherDB()
                cities = db.get_page_city(page=1, size=size)
                db.close()
                for city in cities:
                    lid = city["location_id"]
                    res = self.get_now_weather_no_cache(lid)
                    if res["success"]:
                        self.weather_cache[lid] = {
                            "data": res["data"],
                            "update_time": time.time()
                        }
                self.is_cache_ready = True
                print(f"前{size}个城市缓存预加载完成")
            except Exception as e:
                print(f"缓存预加载异常: {e}")
        threading.Thread(target=task, daemon=True).start()

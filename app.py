import requests
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template

# 加载环境变量
load_dotenv()
print("读取到的API Key：", os.getenv("AMAP_KEY"))  # 测试用，运行后可删除

# 初始化Flask应用
app = Flask(__name__)

# 高德地图API配置
AMAP_KEY = os.getenv("AMAP_KEY") or "你的高德API Key"  # 替换为你的API Key
AMAP_WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo"

def get_weather_data(city_name):
    """
    调用高德API获取天气数据
    :param city_name: 城市名称
    :return: 字典格式的天气数据或错误信息
    """
    params = {
        "key": AMAP_KEY,
        "city": city_name,
        "extensions": "base",
        "output": "json"
    }

    try:
        response = requests.get(AMAP_WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") != "1":
            return {"success": False, "message": f"查询失败：{data.get('info', '未知错误')}"}

        weather_data = data.get("lives", [])
        if not weather_data:
            return {"success": False, "message": f"未找到{city_name}的天气信息，请检查城市名称"}

        # 整理返回数据
        live = weather_data[0]
        result = {
            "success": True,
            "data": {
                "city": live.get("city"),
                "report_time": live.get("reporttime"),
                "temperature": live.get("temperature"),
                "humidity": live.get("humidity"),
                "wind_direction": live.get("winddirection"),
                "wind_power": live.get("windpower"),
                "weather": live.get("weather"),
                "pressure": live.get("pressure")
            }
        }
        return result

    except requests.exceptions.Timeout:
        return {"success": False, "message": "请求超时，请检查网络连接"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": f"网络请求错误：{str(e)}"}
    except Exception as e:
        return {"success": False, "message": f"数据解析错误：{str(e)}"}

# 主页路由
@app.route('/')
def index():
    """渲染前端页面"""
    return render_template('index.html')

# 天气查询API接口
@app.route('/api/weather', methods=['POST'])
def weather_api():
    """处理天气查询的API请求"""
    data = request.get_json()
    city = data.get('city', '').strip()

    if not city:
        return jsonify({"success": False, "message": "请输入有效的城市名称！"})

    # 获取天气数据
    result = get_weather_data(city)
    return jsonify(result)

if __name__ == '__main__':
    # 启动Flask应用（调试模式，生产环境需关闭）
    app.run(debug=True, host='0.0.0.0', port=5000)
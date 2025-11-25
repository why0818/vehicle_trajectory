import folium
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

# 可视化函数：根据速度为轨迹点着色并显示在地图上
def visualize_route_on_map(records, filename='vehicle_trajectory_map.html'):
    # 创建地图对象，初始视图设为数据中心
    map_center = [float(records[0]['lat']), float(records[0]['lon'])]  # 使用第一个点的经纬度作为地图中心
    m = folium.Map(location=map_center, zoom_start=12)

    # 获取最大和最小速度
    min_speed = min([record['speed'] for record in records])
    max_speed = max([record['speed'] for record in records])

    # 添加数据点到地图
    for record in records:
        speed = record['speed']
        # 为了避免除零错误，将分母加上1
        speed_color = plt.cm.viridis((speed - min_speed) / ((max_speed - min_speed) + 1))
        speed_color_hex = mcolors.rgb2hex(speed_color[:3])  # 获取 RGB 值并转为十六进制

        # 添加 CircleMarker 到地图
        folium.CircleMarker(
            location=[float(record['lat']), float(record['lon'])],  # 经纬度
            radius=3,  # 圆的半径
            color=speed_color_hex,  # 圆的边框颜色
            fill=True,  # 填充颜色
            fill_color=speed_color_hex,  # 填充颜色
            fill_opacity=0.6  # 填充透明度
        ).add_to(m)

    # 保存为 HTML 文件
    m.save(filename)
    print(f"地图已保存为 {filename}。")

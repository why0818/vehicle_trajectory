import pandas as pd
import folium
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors  # 导入 matplotlib.colors

# 读取 CSV 文件
df = pd.read_csv('shenzhen.csv')

# 如果数据量非常大，选择前5万条数据（根据需求可以调整）
df = df.head(50000)  # 选择前5万条数据

# 创建地图对象，初始视图设为数据中心
map_center = [df['lat'].mean(), df['lon'].mean()]
m = folium.Map(location=map_center, zoom_start=12)


# 获取最大和最小速度
min_speed = df['speed'].min()
max_speed = df['speed'].max()

# 添加数据点到地图
for index, row in df.iterrows():
    speed = row['speed']
    speed_color = plt.cm.viridis((speed - min_speed) / (max_speed - min_speed))
    speed_color_hex = mcolors.rgb2hex(speed_color)
    folium.CircleMarker(
        location=[row['lat'], row['lon']],  # 经纬度
        radius=3,  # 圆的半径
        color=speed_color_hex,  # 圆的颜色
        fill=True,  # 填充颜色
        fill_color=speed_color_hex,  # 填充颜色
        fill_opacity=0.6  # 透明度
    ).add_to(m)

# 保存为 HTML 文件
m.save('map.html')

print("地图已保存为 map.html。")


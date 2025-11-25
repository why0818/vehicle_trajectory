import happybase
from datetime import datetime
import geohash2
import folium
import numpy as np

def query_vehicle_density_in_area(start_lat, end_lat, start_lon, end_lon, start_time_str, end_time_str, geohash_precision=12):
    # 记录查询开始时间
    query_start_time = datetime.now()

    # 时间转换
    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
    end_time = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M:%S')

    connection = happybase.Connection('localhost', port=9090)
    connection.open()
    table = connection.table('geohash_table')

    # 计算区域的 Geohash 范围，精度一般取7或8，精度越低覆盖范围越大
    geohash_start = geohash2.encode(start_lat, start_lon, precision=geohash_precision)
    geohash_end = geohash2.encode(end_lat, end_lon, precision=geohash_precision)

    records = []

    # 利用scan的start_row和stop_row限制扫描范围，减少数据量
    # 注意这里是基于前缀范围，实际查询可按需求微调
    for key, data in table.scan(row_start=geohash_start, row_stop=geohash_end):
        row_key = key.decode('utf-8')
        
        # 只要前geohash_precision位匹配查询区域即可
        # print(geohash_start)
        # print(row_key)
        if not row_key.startswith(geohash_start[:5]):
            continue

        # 解析时间字段，格式示例： '2014-10-22T03:39:35.000Z'
        time_bytes = data.get(b'cf:time')
        # print(time_bytes)
        if not time_bytes:
            continue
        time_str = time_bytes.decode('utf-8')
        try:
            record_time = datetime.strptime(time_str, '%Y-%m-%dT%H:%M:%S.%fZ')
        except ValueError:
            # 如果格式不匹配可以尝试别的格式或者跳过
            continue
        
        
        if not (start_time <= record_time <= end_time):
            continue
        vehicle_id = data.get(b'cf:id', b'').decode('utf-8')
        # 获取经纬度
        lat = float(data.get(b'cf:lat').decode('utf-8'))
        lon = float(data.get(b'cf:lon').decode('utf-8'))
        speed = float(data.get(b'cf:speed', b'0').decode('utf-8'))

        records.append({
            'id': vehicle_id,
            'time': record_time,
            'lat': lat,
            'lon': lon,
            'speed': speed
        })

    # 输出查询的总时间
    query_end_time = datetime.now()
    elapsed_time = query_end_time - query_start_time
    print(f"查询时间: {elapsed_time}")
    
    connection.close()

    if not records:
        print("未找到符合条件的车辆轨迹")
        return None

    return records


def calculate_vehicle_density(records, grid_size=0.01):
    # 同之前，计算车辆密度并可视化
    latitudes = [r['lat'] for r in records]
    longitudes = [r['lon'] for r in records]
    min_lat, max_lat = min(latitudes), max(latitudes)
    min_lon, max_lon = min(longitudes), max(longitudes)

    lat_grid_count = int((max_lat - min_lat) / grid_size) + 1
    lon_grid_count = int((max_lon - min_lon) / grid_size) + 1

    density_grid = np.zeros((lat_grid_count, lon_grid_count))

    for r in records:
        lat_idx = int((r['lat'] - min_lat) / grid_size)
        lon_idx = int((r['lon'] - min_lon) / grid_size)
        density_grid[lat_idx, lon_idx] += 1

    import folium
    map_center = [(max_lat + min_lat) / 2, (max_lon + min_lon) / 2]
    m = folium.Map(location=map_center, zoom_start=12)

    for i in range(lat_grid_count):
        for j in range(lon_grid_count):
            d = density_grid[i, j]
            if d > 0:
                folium.CircleMarker(
                    location=[min_lat + i * grid_size + grid_size / 2,
                              min_lon + j * grid_size + grid_size / 2],
                    radius=5,
                    color='blue',
                    fill=True,
                    fill_color='blue',
                    fill_opacity=0.6,
                    popup=f'Density: {int(d)}'
                ).add_to(m)

    m.save('vehicle_density_map.html')
    print("车辆密度地图已保存为 vehicle_density_map.html。")


# 用法示例
records = query_vehicle_density_in_area(
    22.53, 22.54, 114.03, 114.04,
    '2014-10-22 14:50:00', '2014-10-22 15:00:00',
    geohash_precision=12
)
print("\n符合条件的车辆轨迹点：")
print(f"{'ID':<10} {'Latitude':<10} {'Longitude':<10} {'Speed':<10} {'Time':<30}")
print("-" * 70)
for r in records:
    print(f"{r['id']:<10} {r['lat']:<10.5f} {r['lon']:<10.5f} {r['speed']:<10.2f} {r['time']}")


if records:
    calculate_vehicle_density(records)


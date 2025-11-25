import happybase
from datetime import datetime
from visualize_route_on_map import visualize_route_on_map

# 查询某辆车某个时间段内的轨迹
def search_id_route(id, start_time_str, end_time_str):
    # 记录查询开始时间
    query_start_time = datetime.now()
    # 连接到 HBase
    connection = happybase.Connection('localhost', port=9090)
    connection.open()
    # 获取表
    table = connection.table('geohash_table')
    # 存储符合查询条件的记录
    records = []
    # 将字符串时间转换为 datetime 对象
    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
    end_time = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M:%S')
    # 使用 scan 查询该 id 的所有轨迹数据
    for key, data in table.scan():
        # 获取 id 字段
        vehicle_id = data.get(b'cf:id')
        if vehicle_id and vehicle_id.decode('utf-8') == str(id):
            # 获取时间字段，并转换为 datetime 对象
            record_time = data.get(b'cf:time')
            if record_time:
                record_time = record_time.decode('utf-8')
                try:
                    # 解析时间字符串，处理 'T' 和 'Z' 字符以及毫秒部分
                    record_time = datetime.strptime(record_time, '%Y-%m-%dT%H:%M:%S.%fZ')
                except ValueError as e:
                    print(f"时间格式错误: {record_time}，错误信息: {e}")
                    continue
                # 检查是否在查询时间段内
                if start_time <= record_time <= end_time:
                    # 获取经纬度字段
                    lat = data.get(b'cf:lat', b'').decode('utf-8')
                    lon = data.get(b'cf:lon', b'').decode('utf-8')
                    speed = float(data.get(b'cf:speed', b'0').decode('utf-8'))  # 获取速度
                    # 将记录添加到记录列表中
                    records.append({
                        'time': record_time,
                        'lat': lat,
                        'lon': lon,
                        'speed': speed
                    })
    # 如果没有找到该车辆的轨迹，返回提示信息
    if not records:
        print(f"未找到 ID 为 {id} 的车辆轨迹")
        connection.close()
        return None
    # 按照时间排序
    records.sort(key=lambda x: x['time'])
    # 获取起始位置和时间，终止位置和时间
    start_record = records[0]
    end_record = records[-1]
    # 输出查询结果
    print(f"车辆 ID: {id}")
    print(f"起始位置：纬度 {start_record['lat']}, 经度 {start_record['lon']}, 时间 {start_record['time']}")
    print(f"终止位置：纬度 {end_record['lat']}, 经度 {end_record['lon']}, 时间 {end_record['time']}")
    # 输出查询的总时间
    query_end_time = datetime.now()
    elapsed_time = query_end_time - query_start_time
    print(f"查询时间: {elapsed_time}")
    # 调用可视化函数
    visualize_route_on_map(records, filename='vehicle_trajectory_map_2.html')
    # 关闭连接
    connection.close()

# 示例使用：查询车辆 ID 为 0，时间段为 '2014-10-22 12:00:00' 到 '2014-10-22 12:50:00'
search_id_route(0, '2014-10-22 12:00:00', '2014-10-22 12:50:00')


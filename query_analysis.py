import happybase

def load_full_data(limit=1_000_000):
    connection = happybase.Connection('localhost', port=9090)
    connection.open()
    table = connection.table('geohash_table')

    data_list = []
    count = 0

    for key, data in table.scan():
        if count >= limit:
            break

        row = {
            'key': key.decode('utf-8'),
            'cf:time': data.get(b'cf:time'),
            'cf:id': data.get(b'cf:id', b'').decode('utf-8'),
            'cf:lat': data.get(b'cf:lat'),
            'cf:lon': data.get(b'cf:lon'),
            'cf:speed': data.get(b'cf:speed', b'0')
        }
        data_list.append(row)
        count += 1

    connection.close()
    return data_list

from datetime import datetime
import geohash2

def filter_records(records, start_lat, end_lat, start_lon, end_lon,
                   start_time_str, end_time_str, geohash_precision=7):
    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
    end_time = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M:%S')

    geohash_prefix = geohash2.encode(start_lat, start_lon, precision=geohash_precision)[:5]

    result = []
    for rec in records:
        if not rec['key'].startswith(geohash_prefix):
            continue

        try:
            time_str = rec['cf:time'].decode('utf-8')
            record_time = datetime.strptime(time_str, '%Y-%m-%dT%H:%M:%S.%fZ')
        except:
            continue

        if not (start_time <= record_time <= end_time):
            continue

        try:
            lat = float(rec['cf:lat'].decode('utf-8'))
            lon = float(rec['cf:lon'].decode('utf-8'))
            speed = float(rec['cf:speed'].decode('utf-8'))
        except:
            continue

        result.append({
            'id': rec['cf:id'],
            'time': record_time,
            'lat': lat,
            'lon': lon,
            'speed': speed
        })

    return result


import matplotlib.pyplot as plt
import time

# 空间+时间范围
start_lat, end_lat = 22.5, 22.6
start_lon, end_lon = 113.8, 114.0
start_time_str = '2014-10-22 03:00:00'
end_time_str = '2014-10-22 04:00:00'

# 加载最多100万行数据
all_data = load_full_data(limit=1_000_000)

row_limits = [10_000, 100_000, 300_000, 500_000, 700_000, 1_000_000]
times = []

for limit in row_limits:
    sub_data = all_data[:limit]
    t0 = time.time()
    _ = filter_records(
        sub_data,
        start_lat, end_lat,
        start_lon, end_lon,
        start_time_str, end_time_str,
        geohash_precision=7
    )
    elapsed = time.time() - t0
    times.append(elapsed)
    print(f"{limit} 行数据耗时：{elapsed:.2f} 秒")

# 画图
plt.figure(figsize=(8, 5))
plt.plot(row_limits, times, marker='o')
plt.xlabel("database size")
plt.ylabel("time")
plt.grid(True)
plt.xticks(row_limits, [f"{x//1000}k" for x in row_limits])
plt.show()


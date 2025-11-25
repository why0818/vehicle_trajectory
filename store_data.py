import pandas as pd
import happybase
import geohash2
import time
from datetime import datetime

# 读取 CSV 文件
csv_file = 'shenzhen.csv'
df = pd.read_csv(csv_file)

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('geohash_table')

# 初始化计数器
inserted_count = 0

# 循环遍历每一行数据
for index, row in df.iterrows():
    # 获取经纬度
    lat = row['lat']
    lon = row['lon']
    
    # 生成 Geohash 编码，精度为 12
    geohash = geohash2.encode(lat, lon, precision=12)
    
    # 构建数据字典
    data = {
        'cf:lat': str(lat),  # 存储纬度
        'cf:lon': str(lon),  # 存储经度
        'cf:speed': str(row['speed']),  # 存储速度
        'cf:time': row['time'],  # 存储时间
    }
    
    # 插入数据，使用 Geohash 作为行键
    table.put(geohash, data)
    
    # 增加插入计数
    inserted_count += 1
    
    # 每隔 1000 条数据输出一次当前时间和插入条数
    if inserted_count % 1000 == 0:
        print(f"插入了 {inserted_count} 条数据，当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    

# 输出最终插入的条数
print(f"数据插入完成，总插入条数: {inserted_count}")

# 关闭连接
connection.close()


import pandas as pd
import happybase
import geohash2
import time
from datetime import datetime

# 读取 CSV 文件
csv_file = 'shenzhen.csv'  # 将这里替换为你的 CSV 文件路径
df = pd.read_csv(csv_file)

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('geohash_table')

# 初始化计数器
inserted_count = 0
batch_size = 1000  # 批量插入的大小
batch = []  # 批量存储数据

# 开始计时
start_time = time.time()

# 开始批量插入
with table.batch(batch_size=batch_size) as batch:
    # 循环遍历每一行数据
    for index, row in df.iterrows():
        # 获取经纬度和 ID
        lat = row['lat']
        lon = row['lon']
        id = row['id']  # 获取 CSV 文件中的 id 字段
        
        # 生成 Geohash 编码，精度为 12
        geohash = geohash2.encode(lat, lon, precision=12)
        
        # 构建数据字典，包含 id 字段
        data = {
            'cf:id': str(id),  # 将 id 字段添加到列族 'cf'
            'cf:lat': str(lat),
            'cf:lon': str(lon),
            'cf:speed': str(row['speed']),
            'cf:time': row['time']
        }
        
        # 使用 Geohash 作为行键，并将数据添加到批次中
        batch.put(geohash, data)
        
        # 增加插入计数
        inserted_count += 1
        
        # 每达到 batch_size 条数据就输出一次
        if inserted_count % 1000 == 0:
            print(f"插入了 {inserted_count} 条数据，当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
# 输出最终插入的条数
print(f"数据插入完成，总插入条数: {inserted_count}")

# 输出总的运行时间
end_time = time.time()
elapsed_time = end_time - start_time
print(f"总插入时间: {elapsed_time:.4f} 秒")

# 关闭连接
connection.close()


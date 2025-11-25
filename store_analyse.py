import pandas as pd
import happybase
import geohash2
import time
import matplotlib.pyplot as plt

# 读取 CSV 文件
csv_file = 'shenzhen.csv'  # 将这里替换为你的 CSV 文件路径
df = pd.read_csv(csv_file)

# 只选择前 10 万条数据
df = df.head(200000)

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('geohash_table')

# 记录不同批量大小的插入时间
batch_sizes = [100, 500, 1000, 3000, 5000, 7000, 9000, 10000]  # 增加新的批量大小
insert_times = []  # 存储不同批量大小的插入时间

# 测试不同批量大小的插入时间
for batch_size in batch_sizes:
    start_time = time.time()
    inserted_count = 0
    
    # 批量插入
    with table.batch(batch_size=batch_size) as batch:
        for index, row in df.iterrows():
            lat = row['lat']
            lon = row['lon']
            geohash = geohash2.encode(lat, lon, precision=12)
            data = {
                'cf:lat': str(lat),
                'cf:lon': str(lon),
                'cf:speed': str(row['speed']),
                'cf:time': row['time']
            }
            batch.put(geohash, data)
            inserted_count += 1
    
    elapsed_time = time.time() - start_time
    insert_times.append(elapsed_time)
    print(f"Batch size {batch_size}: Insertion time {elapsed_time:.4f} seconds")

# 绘制批量大小与插入时间的关系
plt.plot(batch_sizes, insert_times, marker='o')
plt.xlabel('Batch Size')  # 英文图例
plt.ylabel('Total Insertion Time (seconds)')  # 英文图例
plt.title('Batch Size vs Insertion Time')  # 英文图例
plt.show()

# 关闭连接
connection.close()


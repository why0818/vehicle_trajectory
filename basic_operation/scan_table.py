import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 扫描所有数据
for key, data in table.scan():
    print(f"Row: {key} Data: {data}")

# 关闭连接
connection.close()


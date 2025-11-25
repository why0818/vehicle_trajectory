import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 创建一个表，指定列族
connection.create_table(
    'user_table', 
    {'cf': dict()}  # 创建一个名为 cf 的列族
)

# 确认表是否创建成功
print("Table 'user_table' created successfully.")

# 关闭连接
connection.close()


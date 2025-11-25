import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 插入数据
table.put('row1', {'cf:name': 'Alice', 'cf:age': '25'})
table.put('row2', {'cf:name': 'Bob', 'cf:age': '30'})

print("Data inserted successfully.")

# 关闭连接
connection.close()


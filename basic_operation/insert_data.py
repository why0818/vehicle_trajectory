import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 批量插入数据
with table.batch() as batch:
    batch.put('row3', {'cf:name': 'Charlie', 'cf:age': '22'})
    batch.put('row4', {'cf:name': 'David', 'cf:age': '28'})

print("Batch data inserted successfully.")

# 关闭连接
connection.close()


import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 更新数据
table.put('row1', {'cf:name': 'Alice_updated', 'cf:age': '26'})

# 查询更新后的数据
row = table.row('row1')
print("Updated Row 1:", row)

# 关闭连接
connection.close()


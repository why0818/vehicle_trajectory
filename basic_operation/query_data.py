import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 查询数据
row = table.row('row1')
print("Row 1:", row)

# 关闭连接
connection.close()


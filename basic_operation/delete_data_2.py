import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 删除 row2 中的 cf:age 列
table.delete_column('row2', 'cf:age')

# 查询删除后的数据
row = table.row('row2')
print("Updated Row 2:", row)

# 关闭连接
connection.close()


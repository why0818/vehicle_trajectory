import happybase

# 连接到 HBase
connection = happybase.Connection('localhost', port=9090)
connection.open()

# 获取表
table = connection.table('user_table')

# 删除 row1
table.delete('row1')

# 查询已删除的行（应该返回空字典）
row = table.row('row1')
print("Deleted Row 1:", row)

# 关闭连接
connection.close()


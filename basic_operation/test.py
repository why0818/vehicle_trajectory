import happybase

# 连接到 HBase
connection = happybase.Connection('localhost')
connection.open()

# 获取表
table = connection.table('test_table')

# 查询数据
row = table.row('row1')
print(row)

# 插入数据
table.put('row1', {'cf:name': 'hbase_demo'})
# 插入数据
table.put('row2', {'cf:name': 'hbase_demo'})

# 关闭连接
connection.close()


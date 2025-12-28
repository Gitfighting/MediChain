import sqlite3

conn = sqlite3.connect('users.db')
cursor = conn.cursor()

# 查看所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("=" * 50)
print("数据库表列表:")
print("=" * 50)
for table in tables:
    print(f"  📋 {table[0]}")

    # 查看表结构
    cursor.execute(f"PRAGMA table_info({table[0]})")
    columns = cursor.fetchall()
    for col in columns:
        print(f"     - {col[1]} ({col[2]})")
    print()

conn.close()
print("✅ 检查完成！")

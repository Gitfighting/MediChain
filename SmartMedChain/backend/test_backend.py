"""测试后端是否能正常启动"""
import sys
import os

print("=" * 50)
print("测试后端导入...")
print("=" * 50)

try:
    print("1. 测试导入 models...")
    import models
    print("   ✅ models 导入成功")
except Exception as e:
    print(f"   ❌ models 导入失败: {e}")

try:
    print("2. 测试导入 database...")
    import database
    print("   ✅ database 导入成功")
except Exception as e:
    print(f"   ❌ database 导入失败: {e}")

try:
    print("3. 测试导入 auth...")
    import auth
    print("   ✅ auth 导入成功")
except Exception as e:
    print(f"   ❌ auth 导入失败: {e}")

try:
    print("4. 测试导入 rag_engine...")
    import rag_engine
    print("   ✅ rag_engine 导入成功")
except Exception as e:
    print(f"   ❌ rag_engine 导入失败: {e}")

try:
    print("5. 测试导入 routers...")
    from routers import auth as auth_router, chat_history
    print("   ✅ routers 导入成功")
except Exception as e:
    print(f"   ❌ routers 导入失败: {e}")

try:
    print("6. 测试导入 app...")
    import app
    print("   ✅ app 导入成功")
    print("\n🎉 所有模块导入成功！")
except Exception as e:
    print(f"   ❌ app 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("=" * 50)

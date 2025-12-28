"""
测试 SQLite 文档管理功能
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_guest_upload():
    """测试游客上传文档"""
    print("\n" + "="*50)
    print("测试 1: 游客上传文档")
    print("="*50)

    # 创建测试文件
    with open("test_doc.txt", "w", encoding="utf-8") as f:
        f.write("这是一个测试文档\n心率变异性（HRV）是评估自主神经功能的重要指标。")

    # 上传文件（游客模式）
    with open("test_doc.txt", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/api/documents/upload",
            files={"file": ("test_doc.txt", f, "text/plain")}
        )

    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

    # 获取文档列表（游客模式）
    response = requests.get(f"{BASE_URL}/api/documents")
    print(f"\n游客文档列表: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")


def test_user_upload():
    """测试登录用户上传文档"""
    print("\n" + "="*50)
    print("测试 2: 登录用户上传文档")
    print("="*50)

    # 注册用户
    try:
        register_response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "testpass123"
            }
        )
        print(f"注册: {register_response.status_code}")
    except:
        print("用户可能已存在，继续登录...")

    # 登录
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": "testuser",
            "password": "testpass123"
        }
    )

    if login_response.status_code != 200:
        print(f"❌ 登录失败: {login_response.text}")
        return

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✅ 登录成功，Token: {token[:20]}...")

    # 创建测试文件
    with open("test_medical.txt", "w", encoding="utf-8") as f:
        f.write("医学知识测试\n血压正常范围：收缩压 90-140 mmHg，舒张压 60-90 mmHg。")

    # 上传文件（登录用户）
    with open("test_medical.txt", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/api/documents/upload",
            files={"file": ("test_medical.txt", f, "text/plain")},
            headers=headers
        )

    print(f"\n上传状态: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

    # 获取文档列表（登录用户）
    response = requests.get(f"{BASE_URL}/api/documents", headers=headers)
    print(f"\n登录用户文档列表:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def test_database_check():
    """检查数据库中的文档记录"""
    print("\n" + "="*50)
    print("测试 3: 检查数据库记录")
    print("="*50)

    import sqlite3
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # 查询所有文档
    cursor.execute("SELECT * FROM documents")
    docs = cursor.fetchall()

    print(f"数据库中的文档数量: {len(docs)}")
    for doc in docs:
        print(f"  - ID: {doc[0]}, 用户ID: {doc[1]}, 文件名: {doc[2]}, 状态: {doc[7]}, 向量数: {doc[8]}")

    conn.close()


if __name__ == "__main__":
    print("🚀 开始测试 SQLite 文档管理功能")

    try:
        test_guest_upload()
        test_user_upload()
        test_database_check()

        print("\n" + "="*50)
        print("✅ 所有测试完成！")
        print("="*50)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

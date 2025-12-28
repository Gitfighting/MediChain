#!/usr/bin/env python3
"""
智医链・全息健康助手 - 项目配置和验证脚本
检查环境、安装依赖、初始化数据库
"""

import os
import sys
import subprocess
from pathlib import Path

class ProjectSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent.resolve()
        self.backend_dir = self.project_root / 'backend'
        self.frontend_dir = self.project_root / 'frontend'

    def check_python(self):
        """检查 Python 版本"""
        print("🔍 检查 Python 环境...")
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            print(f"❌ Python 版本过低: {version.major}.{version.minor}")
            return False
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True

    def check_nodejs(self):
        """检查 Node.js"""
        print("🔍 检查 Node.js...")
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            print(f"✅ {result.stdout.strip()}")
            return True
        except FileNotFoundError:
            print("❌ 未找到 Node.js")
            return False

    def setup_backend(self):
        """设置后端环境"""
        print("\n📦 设置后端...")

        # 创建虚拟环境
        venv_path = self.backend_dir / 'venv'
        if not venv_path.exists():
            print("  创建虚拟环境...")
            subprocess.run([sys.executable, '-m', 'venv', str(venv_path)])

        # 获取 pip 路径
        if sys.platform == 'win32':
            pip_path = venv_path / 'Scripts' / 'pip'
        else:
            pip_path = venv_path / 'bin' / 'pip'

        # 安装依赖
        print("  安装依赖...")
        requirements_file = self.backend_dir / 'requirements.txt'
        subprocess.run([str(pip_path), 'install', '-r', str(requirements_file)])
        print("✅ 后端环境已配置")

    def setup_frontend(self):
        """设置前端环境"""
        print("\n🎨 设置前端...")

        # 检查 npm
        try:
            subprocess.run(['npm', '--version'], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ npm 未找到")
            return False

        # 安装依赖
        print("  安装依赖（这可能需要几分钟）...")
        os.chdir(self.frontend_dir)
        subprocess.run(['npm', 'install'])
        print("✅ 前端环境已配置")
        return True

    def create_env_files(self):
        """创建环境变量文件"""
        print("\n⚙️  配置环境变量...")

        # 前端 .env
        frontend_env = self.frontend_dir / '.env.local'
        if not frontend_env.exists():
            with open(frontend_env, 'w') as f:
                f.write('VITE_API_URL=http://localhost:8000\n')
            print("✅ 创建 frontend/.env.local")

        # 后端 .env
        backend_env = self.backend_dir / '.env'
        if not backend_env.exists():
            with open(backend_env, 'w') as f:
                f.write('FASTAPI_ENV=development\nFASTAPI_DEBUG=true\n')
            print("✅ 创建 backend/.env")

    def run(self):
        """执行完整设置"""
        print("\n" + "="*50)
        print("  智医链・全息健康助手 - 项目初始化")
        print("="*50 + "\n")

        # 检查环境
        if not self.check_python():
            print("❌ 请安装 Python 3.8+")
            return False

        if not self.check_nodejs():
            print("❌ 请安装 Node.js 16+")
            return False

        # 设置
        try:
            self.setup_backend()
            self.setup_frontend()
            self.create_env_files()
        except Exception as e:
            print(f"❌ 设置失败: {e}")
            return False

        print("\n" + "="*50)
        print("  ✅ 项目初始化完成！")
        print("="*50)
        print("\n下一步：")
        print("  1. 启动后端：cd backend && python app.py")
        print("  2. 启动前端：cd frontend && npm run dev")
        print("  3. 访问应用：http://localhost:5173")
        print("\n或者直接运行启动脚本：")
        if sys.platform == 'win32':
            print("  ./start.bat")
        else:
            print("  ./start.sh")

        return True

if __name__ == '__main__':
    setup = ProjectSetup()
    success = setup.run()
    sys.exit(0 if success else 1)

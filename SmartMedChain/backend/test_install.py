#!/usr/bin/env python3
"""验证所有依赖是否正确安装"""

def test_imports():
    try:
        # 核心框架
        import fastapi
        print("✅ FastAPI:", fastapi.__version__)

        import uvicorn
        print("✅ Uvicorn:", uvicorn.__version__)

        # LangChain 生态
        import langchain
        print("✅ LangChain:", langchain.__version__)

        import langchain_core
        print("✅ LangChain Core:", langchain_core.__version__)

        import langchain_community
        print("✅ LangChain Community:", langchain_community.__version__)

        import langchain_chroma
        print("✅ LangChain Chroma:", getattr(langchain_chroma, '__version__', '已安装'))

        # 智谱 AI
        try:
            import langchain_zhipuai
            print("✅ LangChain ZhipuAI:", getattr(langchain_zhipuai, '__version__', '已安装'))
        except ImportError:
            print("⚠️  智谱 AI 未安装（可选）")

        # 向量数据库
        import chromadb
        print("✅ ChromaDB:", chromadb.__version__)

        # 其他工具
        import dotenv
        print("✅ Python-dotenv 已安装")

        print("\n🎉 所有核心依赖安装成功！")
        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False

if __name__ == "__main__":
    test_imports()

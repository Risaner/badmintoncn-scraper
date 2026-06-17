"""
命令行入口模块
供 pyproject.toml 的 console_scripts 调用
"""

import sys


def main():
    """入口函数，直接调用 main.py 的逻辑"""
    # 将项目根目录加入 path，确保 main.py 的相对导入可用
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if root not in sys.path:
        sys.path.insert(0, root)

    from main import main as _main
    sys.exit(_main())


if __name__ == "__main__":
    main()

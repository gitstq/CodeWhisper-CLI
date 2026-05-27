from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="codewhisper-cli",
    version="1.0.0",
    author="CodeWhisper Team",
    author_email="team@codewhisper.dev",
    description="🚀 智能终端AI编码助手 - 支持多模型切换、代码片段管理、智能提示",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/codewhisper-cli",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Code Generators",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.0",
        "rich>=13.0.0",
        "openai>=1.0.0",
        "aiohttp>=3.8.0",
        "pyyaml>=6.0",
        "prompt-toolkit>=3.0.0",
        "keyring>=24.0.0",
        "pygments>=2.15.0",
        "httpx>=0.25.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "codewhisper=codewhisper.cli:main",
            "cw=codewhisper.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "codewhisper": ["*.yaml", "*.json"],
    },
)
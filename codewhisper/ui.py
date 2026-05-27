"""
终端UI模块 - Rich美化
"""
import re
from typing import List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.table import Table
from rich.box import Box, ROUNDED
from rich.text import Text
from rich.align import Align
from rich.live import Live
from rich.layout import Layout
from rich.progress import Progress, SpinnerColumn, TextColumn
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.util import ClassNotFound

console = Console()


class CodeWhisperUI:
    """CodeWhisper UI管理器"""
    
    # 支持的编程语言映射
    LANGUAGE_MAP = {
        'py': 'python',
        'js': 'javascript',
        'ts': 'typescript',
        'jsx': 'jsx',
        'tsx': 'tsx',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'c',
        'cs': 'csharp',
        'go': 'go',
        'rs': 'rust',
        'rb': 'ruby',
        'php': 'php',
        'swift': 'swift',
        'kt': 'kotlin',
        'scala': 'scala',
        'r': 'r',
        'm': 'matlab',
        'sql': 'sql',
        'sh': 'bash',
        'bash': 'bash',
        'zsh': 'zsh',
        'ps1': 'powershell',
        'html': 'html',
        'css': 'css',
        'scss': 'scss',
        'sass': 'sass',
        'less': 'less',
        'xml': 'xml',
        'yaml': 'yaml',
        'yml': 'yaml',
        'json': 'json',
        'md': 'markdown',
        'dockerfile': 'dockerfile',
        'makefile': 'makefile',
    }
    
    def __init__(self):
        self.console = Console()
        self.current_theme = "monokai"
    
    def print_welcome(self):
        """打印欢迎信息"""
        welcome_text = """
[bold cyan]╔══════════════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]                                                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]   🚀 [bold yellow]CodeWhisper-CLI[/bold yellow] - 智能终端AI编码助手                    [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]                                                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]   支持多AI模型 · 代码片段管理 · 智能提示 · 流式响应          [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]                                                              [bold cyan]║[/bold cyan]
[bold cyan]╚══════════════════════════════════════════════════════════════╝[/bold cyan]
        """
        self.console.print(welcome_text)
        self.console.print("[dim]输入 /help 查看帮助，/exit 退出程序[/dim]\n")
    
    def print_help(self):
        """打印帮助信息"""
        help_table = Table(
            title="📖 CodeWhisper 命令帮助",
            box=ROUNDED,
            show_header=True,
            header_style="bold cyan"
        )
        help_table.add_column("命令", style="bold green")
        help_table.add_column("说明", style="white")
        help_table.add_column("示例", style="dim")
        
        commands = [
            ("/help", "显示帮助信息", "/help"),
            ("/exit, /quit", "退出程序", "/exit"),
            ("/clear", "清屏", "/clear"),
            ("/model", "切换AI模型", "/model openai"),
            ("/models", "列出可用模型", "/models"),
            ("/snippet", "管理代码片段", "/snippet list"),
            ("/history", "查看会话历史", "/history"),
            ("/config", "查看/修改配置", "/config"),
            ("/copy", "复制最后代码块", "/copy"),
        ]
        
        for cmd, desc, example in commands:
            help_table.add_row(cmd, desc, example)
        
        self.console.print(help_table)
        self.console.print("\n[dim]提示: 使用 Tab 键自动补全命令[/dim]\n")
    
    def print_code(self, code: str, language: str = "text", title: str = None):
        """打印代码块"""
        # 标准化语言名称
        lang = self.LANGUAGE_MAP.get(language.lower(), language.lower())
        
        try:
            syntax = Syntax(
                code,
                lang,
                theme=self.current_theme,
                line_numbers=True,
                word_wrap=True
            )
        except:
            syntax = Syntax(code, "text", theme=self.current_theme, line_numbers=True)
        
        if title:
            panel = Panel(
                syntax,
                title=f"[bold cyan]{title}[/bold cyan]",
                border_style="cyan"
            )
            self.console.print(panel)
        else:
            self.console.print(syntax)
    
    def print_markdown(self, text: str):
        """打印Markdown格式文本"""
        md = Markdown(text)
        self.console.print(md)
    
    def print_message(self, role: str, content: str, model: str = ""):
        """打印聊天消息"""
        if role == "user":
            self.console.print(f"\n[bold blue]👤 你:[/bold blue]")
            self.console.print(Panel(content, border_style="blue"))
        else:
            model_info = f" [dim]({model})[/dim]" if model else ""
            self.console.print(f"\n[bold green]🤖 AI{model_info}:[/bold green]")
            
            # 提取代码块并美化显示
            formatted_content = self._format_code_blocks(content)
            self.console.print(formatted_content)
    
    def _format_code_blocks(self, content: str) -> str:
        """格式化内容中的代码块"""
        # 匹配代码块
        code_block_pattern = r'```(\w+)?\n(.*?)```'
        
        def replace_code_block(match):
            lang = match.group(1) or "text"
            code = match.group(2)
            
            # 标准化语言名称
            lang = self.LANGUAGE_MAP.get(lang.lower(), lang.lower())
            
            try:
                syntax = Syntax(code.strip(), lang, theme=self.current_theme, 
                              line_numbers=True, word_wrap=True)
                return f"\n{syntax}\n"
            except:
                return f"\n```\n{code}\n```\n"
        
        # 替换代码块
        formatted = re.sub(code_block_pattern, replace_code_block, content, flags=re.DOTALL)
        return formatted
    
    def print_snippets_list(self, snippets: List):
        """打印代码片段列表"""
        if not snippets:
            self.console.print("[dim]暂无代码片段[/dim]")
            return
        
        table = Table(
            title="📦 代码片段列表",
            box=ROUNDED,
            show_header=True,
            header_style="bold cyan"
        )
        table.add_column("ID", style="dim", width=12)
        table.add_column("标题", style="bold white")
        table.add_column("语言", style="green")
        table.add_column("标签", style="yellow")
        table.add_column("更新时间", style="dim")
        
        for snippet in snippets:
            tags = ", ".join(snippet.tags[:3]) if snippet.tags else "-"
            table.add_row(
                snippet.id[:8],
                snippet.title[:30],
                snippet.language,
                tags,
                snippet.updated_at[:16]
            )
        
        self.console.print(table)
    
    def print_snippet_detail(self, snippet):
        """打印代码片段详情"""
        self.console.print(f"\n[bold cyan]📄 {snippet.title}[/bold cyan]")
        self.console.print(f"[dim]ID: {snippet.id}[/dim]")
        self.console.print(f"[dim]语言: {snippet.language} | 标签: {', '.join(snippet.tags) or '无'}[/dim]")
        if snippet.description:
            self.console.print(f"[dim]描述: {snippet.description}[/dim]")
        self.console.print("")
        
        self.print_code(snippet.code, snippet.language)
    
    def print_history_list(self, sessions: List):
        """打印历史会话列表"""
        if not sessions:
            self.console.print("[dim]暂无历史记录[/dim]")
            return
        
        table = Table(
            title="📜 会话历史",
            box=ROUNDED,
            show_header=True,
            header_style="bold cyan"
        )
        table.add_column("ID", style="dim", width=12)
        table.add_column("标题", style="bold white")
        table.add_column("模型", style="green")
        table.add_column("消息数", style="yellow", justify="right")
        table.add_column("更新时间", style="dim")
        
        for session in sessions:
            model = f"{session.model_provider}/{session.model_name}" if session.model_provider else "-"
            table.add_row(
                session.id[:8],
                session.title[:30],
                model[:20],
                str(len(session.messages)),
                session.updated_at[:16]
            )
        
        self.console.print(table)
    
    def print_config(self, config: dict):
        """打印配置信息"""
        self.console.print("\n[bold cyan]⚙️  当前配置[/bold cyan]\n")
        
        # 默认提供商
        default_provider = config.get('default_provider', 'openai')
        self.console.print(f"[bold]默认提供商:[/bold] {default_provider}")
        
        # 提供商配置
        providers = config.get('providers', {})
        for name, provider_config in providers.items():
            api_key_status = "✅ 已配置" if provider_config.get('api_key') else "❌ 未配置"
            model = provider_config.get('model', '-')
            
            self.console.print(f"\n  [bold]{name}:[/bold]")
            self.console.print(f"    API密钥: {api_key_status}")
            self.console.print(f"    模型: {model}")
    
    def print_models_list(self, providers: List[str], current: str):
        """打印可用模型列表"""
        self.console.print("\n[bold cyan]🤖 可用AI模型[/bold cyan]\n")
        
        for provider in providers:
            status = "[bold green]● 当前使用[/bold green]" if provider == current else "[dim]○[/dim]"
            self.console.print(f"  {status} [bold]{provider}[/bold]")
        
        self.console.print(f"\n[dim]使用 /model <名称> 切换模型[/dim]\n")
    
    def print_success(self, message: str):
        """打印成功消息"""
        self.console.print(f"[bold green]✅ {message}[/bold green]")
    
    def print_error(self, message: str):
        """打印错误消息"""
        self.console.print(f"[bold red]❌ {message}[/bold red]")
    
    def print_warning(self, message: str):
        """打印警告消息"""
        self.console.print(f"[bold yellow]⚠️  {message}[/bold yellow]")
    
    def print_info(self, message: str):
        """打印信息消息"""
        self.console.print(f"[dim]ℹ️  {message}[/dim]")
    
    def create_progress(self) -> Progress:
        """创建进度条"""
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        )
    
    def clear_screen(self):
        """清屏"""
        self.console.clear()
    
    def input_prompt(self, text: str = "") -> str:
        """输入提示"""
        prompt = f"[bold blue]> {text}[/bold blue] " if text else "[bold blue]> [/bold blue]"
        return self.console.input(prompt)
    
    def extract_code_blocks(self, text: str) -> List[tuple]:
        """从文本中提取所有代码块"""
        pattern = r'```(\w+)?\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        return [(lang or "text", code.strip()) for lang, code in matches]
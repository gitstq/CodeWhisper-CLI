"""
CodeWhisper CLI主入口
"""
import os
import sys
import asyncio
import argparse
import pyperclip
from pathlib import Path
from typing import Optional, List

import click
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.key_binding import KeyBindings

from .config import config
from .providers import ProviderManager
from .snippets import SnippetManager
from .history import HistoryManager, ChatSession
from .ui import CodeWhisperUI


class CodeWhisperApp:
    """CodeWhisper应用主类"""
    
    COMMANDS = [
        '/help', '/exit', '/quit', '/clear',
        '/model', '/models', '/config',
        '/snippet', '/snippets',
        '/history', '/copy'
    ]
    
    def __init__(self):
        self.ui = CodeWhisperUI()
        self.snippet_manager = SnippetManager(config.snippets_dir)
        self.history_manager = HistoryManager(config.history_dir, 
                                               config.get('features.max_history', 100))
        self.current_session: Optional[ChatSession] = None
        self.current_provider = None
        self.last_response = ""
        self.running = True
        
        # 初始化提供商
        self._init_provider()
    
    def _init_provider(self):
        """初始化AI提供商"""
        provider_name = config.get('default_provider', 'openai')
        provider_config = config.get_provider_config(provider_name)
        
        self.current_provider = ProviderManager.get_provider(provider_name, provider_config)
        if self.current_provider and not self.current_provider.validate_config():
            self.ui.print_warning(f"{provider_name} 未配置API密钥，请使用 /config 配置")
            self.current_provider = None
    
    def _switch_provider(self, name: str) -> bool:
        """切换提供商"""
        provider_config = config.get_provider_config(name)
        
        if not provider_config:
            self.ui.print_error(f"未知的提供商: {name}")
            return False
        
        provider = ProviderManager.get_provider(name, provider_config)
        if not provider:
            self.ui.print_error(f"无法加载提供商: {name}")
            return False
        
        if not provider.validate_config():
            self.ui.print_error(f"{name} 未配置API密钥")
            return False
        
        self.current_provider = provider
        config.set('default_provider', name)
        self.ui.print_success(f"已切换到 {name}")
        return True
    
    async def _chat(self, message: str):
        """发送聊天消息"""
        if not self.current_provider:
            self.ui.print_error("未配置AI提供商，请使用 /config 配置API密钥")
            return
        
        if not self.current_session:
            self.current_session = self.history_manager.create_session(
                title=message[:30],
                model_provider=config.get('default_provider'),
                model_name=config.get(f'providers.{config.get("default_provider")}.model')
            )
        
        # 添加用户消息
        self.history_manager.add_message(
            self.current_session.id, 'user', message
        )
        
        # 构建消息历史
        messages = [{"role": "system", "content": 
                    "你是一个专业的编程助手，擅长代码编写、调试和优化。"}]
        for msg in self.current_session.messages:
            messages.append({"role": msg.role, "content": msg.content})
        
        # 显示用户消息
        self.ui.print_message("user", message)
        
        # 流式响应
        self.ui.console.print("\n[bold green]🤖 AI:[/bold green] ", end="")
        
        response_text = ""
        try:
            async for chunk in self.current_provider.chat(messages, stream=True):
                response_text += chunk
                self.ui.console.print(chunk, end="")
        except Exception as e:
            self.ui.print_error(f"请求失败: {e}")
            return
        
        self.ui.console.print("\n")
        
        # 保存响应
        self.last_response = response_text
        self.history_manager.add_message(
            self.current_session.id, 'assistant', response_text,
            model=config.get(f'providers.{config.get("default_provider")}.model')
        )
        
        # 自动保存代码片段
        if config.get('features.auto_save_snippets', False):
            code_blocks = self.ui.extract_code_blocks(response_text)
            for i, (lang, code) in enumerate(code_blocks):
                self.snippet_manager.add(
                    title=f"会话代码片段 {self.current_session.id[:8]} #{i+1}",
                    code=code,
                    language=lang,
                    source=f"session:{self.current_session.id}"
                )
    
    def _handle_snippet_command(self, args: List[str]):
        """处理代码片段命令"""
        if not args or args[0] == 'list':
            snippets = self.snippet_manager.list_all()
            self.ui.print_snippets_list(snippets)
        
        elif args[0] == 'add':
            if len(args) < 3:
                self.ui.print_error("用法: /snippet add <标题> <语言> [描述]")
                return
            
            title = args[1]
            language = args[2]
            description = args[3] if len(args) > 3 else ""
            
            self.ui.print_info("请输入代码 (输入空行结束):")
            code_lines = []
            while True:
                line = input()
                if not line:
                    break
                code_lines.append(line)
            
            code = "\n".join(code_lines)
            snippet = self.snippet_manager.add(title, code, language, description)
            self.ui.print_success(f"已保存代码片段: {snippet.id[:8]}")
        
        elif args[0] == 'show':
            if len(args) < 2:
                self.ui.print_error("用法: /snippet show <ID>")
                return
            
            snippet = self.snippet_manager.get(args[1])
            if snippet:
                self.ui.print_snippet_detail(snippet)
            else:
                self.ui.print_error("未找到代码片段")
        
        elif args[0] == 'delete':
            if len(args) < 2:
                self.ui.print_error("用法: /snippet delete <ID>")
                return
            
            if self.snippet_manager.delete(args[1]):
                self.ui.print_success("已删除代码片段")
            else:
                self.ui.print_error("未找到代码片段")
        
        elif args[0] == 'search':
            query = args[1] if len(args) > 1 else ""
            snippets = self.snippet_manager.search(query)
            self.ui.print_snippets_list(snippets)
        
        elif args[0] == 'export':
            if len(args) < 2:
                self.ui.print_error("用法: /snippet export <文件路径>")
                return
            
            format = args[2] if len(args) > 2 else "json"
            self.snippet_manager.export(args[1], format)
            self.ui.print_success(f"已导出到 {args[1]}")
        
        else:
            self.ui.print_info("代码片段命令:")
            self.ui.console.print("  list    - 列出所有片段")
            self.ui.console.print("  add     - 添加片段")
            self.ui.console.print("  show    - 查看片段详情")
            self.ui.console.print("  delete  - 删除片段")
            self.ui.console.print("  search  - 搜索片段")
            self.ui.console.print("  export  - 导出片段")
    
    def _handle_history_command(self, args: List[str]):
        """处理历史命令"""
        if not args or args[0] == 'list':
            sessions = self.history_manager.list_sessions(limit=20)
            self.ui.print_history_list(sessions)
        
        elif args[0] == 'clear':
            self.history_manager.clear_all()
            self.ui.print_success("已清空所有历史记录")
        
        elif args[0] == 'stats':
            stats = self.history_manager.get_stats()
            self.ui.console.print(f"\n[bold cyan]📊 历史统计[/bold cyan]")
            self.ui.console.print(f"  总会话数: {stats['total_sessions']}")
            self.ui.console.print(f"  总消息数: {stats['total_messages']}")
            self.ui.console.print(f"  存储位置: {stats['storage_dir']}")
        
        else:
            self.ui.print_info("历史命令:")
            self.ui.console.print("  list   - 列出会话")
            self.ui.console.print("  clear  - 清空历史")
            self.ui.console.print("  stats  - 统计信息")
    
    def _handle_config_command(self, args: List[str]):
        """处理配置命令"""
        if not args:
            self.ui.print_config(config._config)
            return
        
        if args[0] == 'set':
            if len(args) < 3:
                self.ui.print_error("用法: /config set <键> <值>")
                return
            
            key = args[1]
            value = args[2]
            config.set(key, value)
            self.ui.print_success(f"已设置 {key} = {value}")
        
        elif args[0] == 'get':
            if len(args) < 2:
                self.ui.print_error("用法: /config get <键>")
                return
            
            value = config.get(args[1])
            self.ui.console.print(f"{args[1]} = {value}")
        
        elif args[0] == 'apikey':
            if len(args) < 3:
                self.ui.print_error("用法: /config apikey <提供商> <密钥>")
                return
            
            provider = args[1]
            api_key = args[2]
            config.set_api_key(provider, api_key)
            self.ui.print_success(f"已设置 {provider} 的API密钥")
        
        else:
            self.ui.print_info("配置命令:")
            self.ui.console.print("  set <key> <value>     - 设置配置项")
            self.ui.console.print("  get <key>             - 获取配置项")
            self.ui.console.print("  apikey <provider> <key> - 设置API密钥")
    
    def _handle_command(self, cmd: str, args: List[str]):
        """处理命令"""
        if cmd in ['/exit', '/quit']:
            self.running = False
            self.ui.print_info("再见! 👋")
        
        elif cmd == '/help':
            self.ui.print_help()
        
        elif cmd == '/clear':
            self.ui.clear_screen()
            self.ui.print_welcome()
        
        elif cmd == '/model':
            if args:
                self._switch_provider(args[0])
            else:
                self.ui.console.print(f"当前模型: {config.get('default_provider')}")
        
        elif cmd == '/models':
            providers = ProviderManager.list_providers()
            current = config.get('default_provider')
            self.ui.print_models_list(providers, current)
        
        elif cmd in ['/snippet', '/snippets']:
            self._handle_snippet_command(args)
        
        elif cmd == '/history':
            self._handle_history_command(args)
        
        elif cmd == '/config':
            self._handle_config_command(args)
        
        elif cmd == '/copy':
            code_blocks = self.ui.extract_code_blocks(self.last_response)
            if code_blocks:
                pyperclip.copy(code_blocks[-1][1])
                self.ui.print_success("已复制最后代码块到剪贴板")
            else:
                self.ui.print_warning("没有可复制的代码块")
        
        else:
            self.ui.print_error(f"未知命令: {cmd}")
    
    async def run_interactive(self):
        """运行交互模式"""
        self.ui.print_welcome()
        
        # 设置命令补全
        completer = WordCompleter(self.COMMANDS)
        session = PromptSession(completer=completer)
        
        while self.running:
            try:
                user_input = await session.prompt_async(
                    self.ui.input_prompt(),
                    multiline=False
                )
                
                user_input = user_input.strip()
                if not user_input:
                    continue
                
                # 解析命令
                if user_input.startswith('/'):
                    parts = user_input.split()
                    cmd = parts[0]
                    args = parts[1:] if len(parts) > 1 else []
                    self._handle_command(cmd, args)
                else:
                    # 普通聊天消息
                    await self._chat(user_input)
            
            except KeyboardInterrupt:
                self.ui.print_info("\n使用 /exit 退出程序")
            except EOFError:
                break
            except Exception as e:
                self.ui.print_error(f"错误: {e}")
        
        self.ui.print_info("感谢使用 CodeWhisper! 🚀")


@click.group(invoke_without_command=True)
@click.pass_context
def main(ctx):
    """CodeWhisper-CLI - 智能终端AI编码助手"""
    if ctx.invoked_subcommand is None:
        # 运行交互模式
        app = CodeWhisperApp()
        asyncio.run(app.run_interactive())


@main.command()
@click.argument('message')
def ask(message):
    """发送单条消息"""
    app = CodeWhisperApp()
    asyncio.run(app._chat(message))


@main.command()
def config_cmd():
    """查看配置"""
    app = CodeWhisperApp()
    app.ui.print_config(config._config)


@main.command()
def snippets():
    """列出代码片段"""
    app = CodeWhisperApp()
    snippets = app.snippet_manager.list_all()
    app.ui.print_snippets_list(snippets)


@main.command()
def history():
    """查看历史"""
    app = CodeWhisperApp()
    sessions = app.history_manager.list_sessions(limit=20)
    app.ui.print_history_list(sessions)


if __name__ == '__main__':
    main()
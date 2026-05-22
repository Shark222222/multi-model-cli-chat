from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from prompt_toolkit import PromptSession as PTSe
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

from .config import load_config
from .clients import get_client
from .clients.base import ChatResponse
from .session import Session

console = Console()

MODELS = ["deepseek", "minimax", "mimo"]
COMMANDS = ["/help", "/switch", "/save", "/load", "/clear", "/stats", "/quit", "/model"]


def print_help():
    text = """
    /help      显示帮助信息
    /switch    切换模型（/switch deepseek|minimax|mimo）
    /model     查看当前模型
    /save      保存对话到文件（/save [文件名]）
    /load      加载历史对话（/load 文件路径）
    /clear     清空当前对话上下文
    /stats     查看 Token 统计
    /quit      退出程序
    """
    console.print(Panel(text.strip(), title="可用命令"))


def print_stats(session: Session):
    stats = session.get_statistics()
    if stats["rounds"] == 0:
        console.print("[yellow]暂无对话统计[/yellow]")
        return

    table = Table(title="对话统计")
    table.add_column("指标", style="cyan")
    table.add_column("数值", style="green")

    table.add_row("对话轮次", str(stats["rounds"]))
    table.add_row("累计输入 Token", f"{stats['total_prompt_tokens']:,}")
    table.add_row("累计输出 Token", f"{stats['total_completion_tokens']:,}")
    table.add_row("累计总 Token", f"{stats['total_tokens']:,}")
    table.add_row("累计耗时 (秒)", f"{stats['total_elapsed']:.2f}")

    if session.token_stats:
        last = session.token_stats[-1]
        table.add_row("─── 上次对话 ───", "───")
        table.add_row("模型", last["model"])
        table.add_row("输入 Token", f"{last['prompt_tokens']:,}")
        table.add_row("输出 Token", f"{last['completion_tokens']:,}")
        table.add_row("响应时间 (秒)", f"{last['elapsed_seconds']:.2f}")

    console.print(table)


def run_cli():
    config = load_config()
    session = Session(save_dir=config.get("session", {}).get("save_dir", "./sessions"))

    current_model = config.get("defaults", {}).get("model", "deepseek")
    if current_model not in MODELS:
        current_model = MODELS[0]

    try:
        client = get_client(current_model, config)
    except Exception as e:
        console.print(f"[red]初始化客户端失败: {e}[/red]")
        return

    console.print(Panel("[bold green]Multi-Model CLI Chat[/bold green]"), justify="center")
    console.print(f"当前模型: [bold cyan]{current_model}[/bold cyan] | 输入 /help 查看命令")

    pt_session = PTSe(
        history=FileHistory(".chat_history"),
        auto_suggest=AutoSuggestFromHistory(),
    )

    while True:
        try:
            user_input = pt_session.prompt("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]再见！[/yellow]")
            break

        if not user_input:
            continue

        # 处理命令
        if user_input.startswith("/"):
            parts = user_input.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""

            if cmd == "/quit":
                console.print("[yellow]再见！[/yellow]")
                break

            elif cmd == "/help":
                print_help()

            elif cmd == "/model":
                console.print(f"当前模型: [bold cyan]{current_model}[/bold cyan]")

            elif cmd == "/switch":
                target = arg.strip().lower()
                if target not in MODELS:
                    console.print(f"[red]不支持的模型: {target}，可选: {MODELS}[/red]")
                else:
                    try:
                        client = get_client(target, config)
                        current_model = target
                        console.print(f"[green]已切换到: {current_model}[/green]")
                    except Exception as e:
                        console.print(f"[red]切换失败: {e}[/red]")

            elif cmd == "/clear":
                session.clear()
                console.print("[green]对话上下文已清空[/green]")

            elif cmd == "/stats":
                print_stats(session)

            elif cmd == "/save":
                try:
                    filename = arg if arg else None
                    path = session.save(filename)
                    console.print(f"[green]对话已保存到: {path}[/green]")
                except Exception as e:
                    console.print(f"[red]保存失败: {e}[/red]")

            elif cmd == "/load":
                if not arg:
                    console.print("[red]用法: /load 文件路径[/red]")
                else:
                    try:
                        session.load(arg)
                        console.print(f"[green]已从 {arg} 加载对话历史 ({len(session.messages)} 条消息)[/green]")
                    except Exception as e:
                        console.print(f"[red]加载失败: {e}[/red]")

            else:
                console.print(f"[red]未知命令: {cmd}，输入 /help 查看帮助[/red]")
            continue

        # 发送消息
        session.add_message("user", user_input)

        console.print(f"\n[dim]{current_model}:[/dim]")
        try:
            response = client.chat(session.messages)
        except Exception as e:
            console.print(f"[red]请求失败: {e}[/red]")
            # 移除失败的用户消息
            session.messages.pop()
            continue

        session.add_message("assistant", response.content)
        session.record_usage(current_model, response)

        console.print(response.content)

        # 实时统计本次对话
        console.print(
            f"\n[dim]输入: {response.prompt_tokens} tokens | "
            f"输出: {response.completion_tokens} tokens | "
            f"耗时: {response.elapsed_seconds}s[/dim]"
        )

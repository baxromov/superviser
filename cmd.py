"""Command-line interface for the multi-agent system."""

import sys
import argparse
import logging
from typing import Optional

from graph import MultiAgentSystem
from registry import AGENTS_REGISTRY

logger = logging.getLogger(__name__)


def setup_cli() -> argparse.ArgumentParser:
    """Set up command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent System CLI - LangGraph + LangChain + AzureChatOpenAI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cmd.py chat "create a sales report and email it to john@example.com"
  python cmd.py chat "make me an Excel file with sample data"
  python cmd.py agents
  python cmd.py health
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Chat command
    chat_parser = subparsers.add_parser("chat", help="Chat with the multi-agent system")
    chat_parser.add_argument("message", help="Your message to the agents")
    chat_parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    # Agents command
    agents_parser = subparsers.add_parser("agents", help="List available agents")

    # Health command
    health_parser = subparsers.add_parser("health", help="Check system health")

    # Interactive command
    interactive_parser = subparsers.add_parser("interactive", help="Start interactive chat mode")
    interactive_parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    return parser


def list_agents():
    """List all available agents and their capabilities."""
    print("\n🤖 Available Agents:")
    print("=" * 50)

    agents = AGENTS_REGISTRY.get_all_agents()

    if not agents:
        print("No agents registered.")
        return

    for name, info in agents.items():
        print(f"\n📋 Agent: {name}")
        print(f"   Description: {info.description}")

    print(f"\n✅ Total agents: {len(agents)}")


def check_health() -> bool:
    """Check system health."""
    print("\n🔍 Checking system health...")

    try:
        system = MultiAgentSystem()
        is_healthy = system.health_check()

        if is_healthy:
            print("✅ System is healthy and ready")
            return True
        else:
            print("❌ System health check failed")
            return False

    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False


def chat_with_agents(message: str, verbose: bool = False) -> str:
    """Send a message to the agent system and get response."""
    if verbose:
        logging.getLogger().setLevel(logging.INFO)

    try:
        print(f"\n💬 User: {message}")
        print("\n🤖 Agents working...")

        system = MultiAgentSystem()
        response = system.process_request(message)

        print(f"\n✅ Response: {response}")
        return response

    except Exception as e:
        error_msg = f"❌ Error: {e}"
        print(error_msg)
        return error_msg


def interactive_mode(verbose: bool = False):
    """Start interactive chat mode."""
    if verbose:
        logging.getLogger().setLevel(logging.INFO)

    print("\n🎯 Interactive Multi-Agent Chat Mode")
    print("=" * 40)
    print("Type 'quit', 'exit', or 'q' to exit")
    print("Type 'agents' to list available agents")
    print("Type 'help' for commands")
    print("=" * 40)

    try:
        system = MultiAgentSystem()

        while True:
            try:
                user_input = input("\n💬 You: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye!")
                    break

                if user_input.lower() == 'agents':
                    list_agents()
                    continue

                if user_input.lower() == 'help':
                    print("\n🆘 Available commands:")
                    print("  - Type any message to chat with agents")
                    print("  - 'agents' - List available agents")
                    print("  - 'quit'/'exit'/'q' - Exit interactive mode")
                    continue

                print("\n🤖 Agents working...")
                response = system.process_request(user_input)
                print(f"\n✅ Agents: {response}")

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Goodbye!")
                break

    except Exception as e:
        print(f"\n❌ Interactive mode error: {e}")


def main():
    """Main CLI entry point."""
    parser = setup_cli()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Set logging level
    logging.basicConfig(
        level=logging.WARNING,  # Default to WARNING to reduce noise
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    try:
        if args.command == "chat":
            chat_with_agents(args.message, getattr(args, 'verbose', False))

        elif args.command == "agents":
            list_agents()

        elif args.command == "health":
            success = check_health()
            sys.exit(0 if success else 1)

        elif args.command == "interactive":
            interactive_mode(getattr(args, 'verbose', False))

        else:
            parser.print_help()

    except KeyboardInterrupt:
        print("\n\n👋 Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
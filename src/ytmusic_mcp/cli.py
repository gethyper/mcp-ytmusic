"""CLI: init, auth, status, serve."""

import argparse
import json
import sys

from ytmusic_mcp.auth import ensure_config_dir, setup_auth, auth_status, is_authenticated


def cmd_init(_args):
    """Initialize config directory."""
    path = ensure_config_dir()
    print(f"Config directory ready: {path}")


def cmd_auth(args):
    """Run browser auth setup."""
    headers_raw = None
    if args.headers_file:
        with open(args.headers_file) as f:
            headers_raw = f.read()
        print(f"Reading headers from: {args.headers_file}")
    else:
        print("YouTube Music Browser Auth Setup")
        print("=" * 40)
        print()
        print("Steps:")
        print("1. Open Chrome and go to https://music.youtube.com")
        print("2. Make sure you're logged in")
        print("3. Open DevTools (F12) → Network tab")
        print("4. Click on any request to music.youtube.com")
        print("5. Right-click the request → Copy → Copy request headers")
        print("6. Paste below when prompted")
        print()
        print("Tip: you can also use --headers-file to pass a file with headers")
        print()

    try:
        path = setup_auth(headers_raw=headers_raw)
        print(f"\nAuth saved to: {path}")
        print("Run 'ytmusic-mcp status' to verify.")
    except Exception as e:
        print(f"\nAuth setup failed: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_status(_args):
    """Check auth status."""
    status = auth_status()
    print(json.dumps(status, indent=2))
    if not status.get("authenticated"):
        print("\nNot authenticated. Run 'ytmusic-mcp auth' first.")
        sys.exit(1)
    elif not status.get("valid"):
        print(f"\nAuth file exists but validation failed: {status.get('error')}")
        sys.exit(1)
    else:
        print(f"\nAuthenticated as: {status.get('account_name', 'unknown')}")


def cmd_serve(_args):
    """Run the MCP server."""
    from ytmusic_mcp.server import main as serve_main
    serve_main()


def main():
    parser = argparse.ArgumentParser(
        prog="ytmusic-mcp",
        description="YouTube Music MCP server for Claude Code",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("init", help="Initialize config directory")
    auth_parser = sub.add_parser("auth", help="Run browser auth setup")
    auth_parser.add_argument("--headers-file", help="File containing request headers (instead of interactive prompt)")
    sub.add_parser("status", help="Check auth status")
    sub.add_parser("serve", help="Run the MCP server")

    args = parser.parse_args()

    commands = {
        "init": cmd_init,
        "auth": cmd_auth,
        "status": cmd_status,
        "serve": cmd_serve,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

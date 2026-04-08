"""Run the JailBreak server locally: python -m app --local"""

import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="JailBreak API server")
    parser.add_argument(
        "--local",
        action="store_true",
        help="Enable local mode: serves the browser UI at / and stores progress in data/sessions.json",
    )
    parser.add_argument(
        "--reset-user-data",
        action="store_true",
        help="Delete local session data (data/sessions.json) before starting",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.reset_user_data:
        session_file = Path(__file__).resolve().parent.parent / "data" / "sessions.json"
        if session_file.exists():
            session_file.unlink()
            print(f"Deleted {session_file}")
        else:
            print("No session data to reset.")

    if args.local:
        os.environ["LOCAL_MODE"] = "true"

    os.environ["_JAILBREAK_HOST"] = args.host
    os.environ["_JAILBREAK_PORT"] = str(args.port)

    import uvicorn
    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=True)


if __name__ == "__main__":
    main()

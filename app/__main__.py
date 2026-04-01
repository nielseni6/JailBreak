"""Run the JailBreak server locally: python -m app --local"""

import argparse
import os


def main() -> None:
    parser = argparse.ArgumentParser(description="JailBreak API server")
    parser.add_argument(
        "--local",
        action="store_true",
        help="Enable local mode: serves the browser UI at / and stores progress in data/sessions.json",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.local:
        os.environ["LOCAL_MODE"] = "true"

    import uvicorn
    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=True)


if __name__ == "__main__":
    main()

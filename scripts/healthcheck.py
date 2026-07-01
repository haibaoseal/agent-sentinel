import argparse
import json
import urllib.error
import urllib.request


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Agent Sentinel API health.")
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000/api/health/deep",
        help="Health endpoint URL.",
    )
    args = parser.parse_args()

    try:
        with urllib.request.urlopen(args.url, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Health check failed: {exc}")
        return 1

    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if payload.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())

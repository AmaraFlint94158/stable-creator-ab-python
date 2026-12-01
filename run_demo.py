from __future__ import annotations

import argparse

from src.creator_split import CreatorRequest, assign_and_plan
from src.infrai_client import InfraiClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan a stable creator delivery assignment")
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--flag-key", required=True)
    args = parser.parse_args()
    request = CreatorRequest(args.user_id, "asset-001", "Your download is ready", "transcode-001")
    plan = assign_and_plan(InfraiClient(), request, args.flag_key)
    print(plan)


if __name__ == "__main__":
    main()


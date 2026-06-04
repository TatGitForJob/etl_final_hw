from __future__ import annotations

import argparse
from pathlib import Path

from kafka import KafkaProducer


def main() -> None:
    parser = argparse.ArgumentParser(description="Send generated JSONL loan events to local Kafka.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--topic", default="loan-applications")
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--limit", type=int, default=0, help="0 means send all records.")
    args = parser.parse_args()

    producer = KafkaProducer(bootstrap_servers=args.bootstrap_servers, value_serializer=lambda value: value)
    sent = 0
    with Path(args.input).open("rb") as handle:
        for line in handle:
            if line.strip():
                producer.send(args.topic, line.strip())
                sent += 1
                if args.limit and sent >= args.limit:
                    break
    producer.flush()
    producer.close()
    print(f"sent={sent} topic={args.topic}")


if __name__ == "__main__":
    main()

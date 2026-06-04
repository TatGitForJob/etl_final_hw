from __future__ import annotations

import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from stream_flatten_loans import LOAN_EVENT_SCHEMA


def run(topic: str, output_path: str, checkpoint_path: str, bootstrap_servers: str) -> None:
    spark = (
        SparkSession.builder.appName("local-kafka-stream-flatten-loans")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )
    events = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", bootstrap_servers)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .load()
    )
    parsed = events.select(F.from_json(F.col("value").cast("string"), LOAN_EVENT_SCHEMA).alias("event")).select("event.*")
    flat = parsed.select(
        "application_id",
        F.col("customer.customer_id").alias("customer_id"),
        F.col("customer.region").alias("region_code"),
        F.col("loan.amount").alias("amount"),
        F.col("loan.term_months").alias("term_months"),
        F.col("scoring.score").alias("score"),
        F.col("scoring.risk_level").alias("risk_level"),
        F.concat_ws(",", F.transform("documents", lambda doc: F.concat_ws(":", doc["type"], doc["status"]))).alias(
            "documents"
        ),
        "decision_status",
        "submitted_at",
    )
    query = (
        flat.writeStream.format("parquet")
        .option("path", output_path)
        .option("checkpointLocation", checkpoint_path)
        .trigger(availableNow=True)
        .start()
    )
    query.awaitTermination()
    spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Read local Kafka topic and flatten loan JSON events.")
    parser.add_argument("--topic", default="loan-applications")
    parser.add_argument("--output", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    args = parser.parse_args()
    run(args.topic, args.output, args.checkpoint, args.bootstrap_servers)


if __name__ == "__main__":
    main()

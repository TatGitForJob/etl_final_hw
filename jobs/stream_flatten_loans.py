from __future__ import annotations

import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, IntegerType, StringType, StructField, StructType


LOAN_EVENT_SCHEMA = StructType(
    [
        StructField("application_id", StringType(), False),
        StructField(
            "customer",
            StructType([StructField("customer_id", StringType(), False), StructField("region", StringType(), False)]),
            False,
        ),
        StructField(
            "loan",
            StructType([StructField("amount", IntegerType(), False), StructField("term_months", IntegerType(), False)]),
            False,
        ),
        StructField(
            "scoring",
            StructType([StructField("score", IntegerType(), False), StructField("risk_level", StringType(), False)]),
            False,
        ),
        StructField(
            "documents",
            ArrayType(StructType([StructField("type", StringType(), False), StructField("status", StringType(), False)])),
            False,
        ),
        StructField("decision_status", StringType(), False),
        StructField("submitted_at", StringType(), False),
    ]
)


def run(input_path: str, output_path: str) -> None:
    spark = (
        SparkSession.builder.appName("local-stream-flatten-loans")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )
    try:
        events = spark.read.schema(LOAN_EVENT_SCHEMA).json(input_path)
        flat = events.select(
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
        flat.write.mode("overwrite").parquet(output_path)
    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Flatten nested loan events with PySpark.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    run(args.input, args.output)


if __name__ == "__main__":
    main()

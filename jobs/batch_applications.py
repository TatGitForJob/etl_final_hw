from __future__ import annotations

import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import BooleanType, IntegerType, StringType, StructField, StructType, TimestampType


APPLICATION_SCHEMA = StructType(
    [
        StructField("application_id", StringType(), False),
        StructField("event_time", TimestampType(), False),
        StructField("customer_id", StringType(), False),
        StructField("region_code", StringType(), False),
        StructField("product_type", StringType(), False),
        StructField("requested_amount", IntegerType(), False),
        StructField("term_months", IntegerType(), False),
        StructField("credit_score", IntegerType(), False),
        StructField("risk_level", StringType(), False),
        StructField("decision_status", StringType(), False),
        StructField("approved_amount", IntegerType(), False),
        StructField("channel", StringType(), False),
        StructField("employee_review_flag", BooleanType(), False),
        StructField("processing_time_sec", IntegerType(), False),
    ]
)


def run(input_path: str, output_path: str) -> None:
    spark = (
        SparkSession.builder.appName("local-batch-applications")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )
    try:
        applications = spark.read.csv(input_path, header=True, schema=APPLICATION_SCHEMA)
        summary = (
            applications.groupBy("region_code", "product_type", "decision_status")
            .agg(
                F.count("*").alias("applications"),
                F.sum("requested_amount").cast("long").alias("requested_amount_sum"),
                F.sum("approved_amount").cast("long").alias("approved_amount_sum"),
                F.round(F.avg("processing_time_sec"), 2).alias("processing_time_avg"),
                F.round(F.avg("credit_score"), 2).alias("credit_score_avg"),
            )
            .orderBy("region_code", "product_type", "decision_status")
        )
        summary.write.mode("overwrite").parquet(output_path)
    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate credit applications with PySpark.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    run(args.input, args.output)


if __name__ == "__main__":
    main()

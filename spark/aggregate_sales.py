"""Distributed aggregation demo. Run after src/etl_pandas.py."""
from pathlib import Path
from pyspark.sql import SparkSession, functions as F

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/processed/sales_clean.csv"
OUTPUT = ROOT / "data/processed/spark_monthly_revenue"

spark = SparkSession.builder.appName("SalesEngineeringBI").getOrCreate()
df = spark.read.option("header", True).option("inferSchema", True).csv(str(INPUT))
# Transformations are lazy; groupBy is executed when write() triggers an action.
monthly = (df.withColumn("order_date", F.to_date("order_date"))
    .groupBy(F.year("order_date").alias("year"), F.month("order_date").alias("month"))
    .agg(F.sum("net_amount").alias("revenue"), F.countDistinct("order_id").alias("orders"))
    .orderBy("year", "month"))
monthly.write.mode("overwrite").parquet(str(OUTPUT))
monthly.show(12, truncate=False)
spark.stop()

PYTHON ?= python3
DATA_DIR ?= data

.PHONY: test generate transfer batch stream all dashboard kafka-up kafka-down kafka-produce kafka-stream

test:
	$(PYTHON) -m pytest -q

generate:
	PYTHONPATH=src $(PYTHON) -m local_etl.cli --data-dir $(DATA_DIR) generate

transfer:
	PYTHONPATH=src $(PYTHON) -m local_etl.cli --data-dir $(DATA_DIR) transfer

batch:
	PYTHONPATH=src $(PYTHON) -m local_etl.cli --data-dir $(DATA_DIR) batch

stream:
	PYTHONPATH=src $(PYTHON) -m local_etl.cli --data-dir $(DATA_DIR) stream

all:
	PYTHONPATH=src $(PYTHON) -m local_etl.cli --data-dir $(DATA_DIR) all

dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py -- --data-dir $(DATA_DIR)

kafka-up:
	docker compose up -d kafka

kafka-down:
	docker compose down

kafka-produce:
	$(PYTHON) scripts/kafka_producer.py --input $(DATA_DIR)/source/loan_events.jsonl --topic loan-applications

kafka-stream:
	spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.1 jobs/kafka_stream_flatten_loans.py --topic loan-applications --output $(DATA_DIR)/mart/loan_events_from_kafka --checkpoint $(DATA_DIR)/checkpoints/loan_events_from_kafka

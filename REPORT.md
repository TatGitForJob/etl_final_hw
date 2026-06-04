# Отчет по итоговому ДЗ. Модуль 4 ETL
Выполнил Шайдуллин Шамиль Рамилевич ДЕ2025

«В основу решения положена конфиденциальная
информация»

## Цель
Так как у меня нет промокодов на Yandex Cloud,  я реализовал локальный вариант задания по итоговому дз модуль 4. Все облачные сервисы заменены локальными аналогами с сохранением логики ETL/Streaming-процессов.

## Замена облачной инфраструктуры

| Компонент ТЗ | Локальная замена |
| --- | --- |
| Yandex DataBase | CSV-источник `data/source/transactions_v2.csv`, YQL в `sql/` |
| Object Storage | Каталог `data/object_storage/` с parquet-разделами |
| Yandex DataTransfer | Python transfer `src/local_etl/transfer.py` |
| Yandex Data Processing | PySpark jobs в `jobs/` |
| Managed Airflow | DAG `dags/local_etl_final_hw_dag.py` |
| Managed Kafka | Docker Kafka из `docker-compose.yml` |
| DataLens | Streamlit dashboard `dashboard/app.py` |

## Задание 1. DataTransfer

Создана схема `transactions_v2` в `sql/01_create_ydb_transactions_v2.yql` и пример вставки в `sql/02_insert_sample_transactions_v2.yql`.

Генератор `generate_transactions_csv` создает данные по требуемой структуре:

```text
call_id, call_time, client_id, region_code, campaign_type,
call_status, client_response, duration_sec, follow_up_required
```

Локальный transfer читает CSV и пишет parquet в object-storage-style раздел:

```text
data/object_storage/dataset=transactions_v2/dt=2026-05-01/part-00000.parquet
```

## Задание 2. Airflow и PySpark batch

Файл `jobs/batch_applications.py` читает `applications.csv`, агрегирует заявки по `region_code`, `product_type`, `decision_status` и пишет витрину:

```text
data/mart/applications_summary/
```

Витрина содержит количество заявок, суммы запрошенных и одобренных сумм, среднее время обработки и средний credit score.

Airflow DAG `local_etl_final_hw` выполняет шаги:

1. Генерация исходных данных.
2. Transfer `transactions_v2`.
3. Batch PySpark job.
4. Flattening stream events.

## Задание 3. Kafka и PySpark streaming

Подготовлены два режима:

- `jobs/stream_flatten_loans.py` - офлайн-проверка того же преобразования из JSONL.
- `jobs/kafka_stream_flatten_loans.py` - Spark Structured Streaming чтение из Kafka topic `loan-applications`.

JSON события расплющиваются из структуры:

```json
{
  "application_id": "loan_784512",
  "customer": {"customer_id": "cust_441", "region": "DE-HE"},
  "loan": {"amount": 15000, "term_months": 36},
  "scoring": {"score": 712, "risk_level": "medium"},
  "documents": [{"type": "passport", "status": "verified"}],
  "decision_status": "manual_review",
  "submitted_at": "2026-05-01T10:15:11Z"
}
```

В плоский parquet с полями:

```text
application_id, customer_id, region_code, amount, term_months,
score, risk_level, documents, decision_status, submitted_at
```

## Задание 4. Визуализация

Dashboard реализован в `dashboard/app.py`. Он читает parquet-витрины и показывает:

- общее количество заявок;
- сумму одобренных заявок;
- среднее время обработки;
- воронку решений по продуктам;
- одобренные суммы по регионам;
- распределение streaming-событий по risk level.

SQL-запросы для dashboard сохранены в `sql/04_dashboard_queries.sql`.

## Как проверить

Минимальный end-to-end:

```bash
PYTHONPATH=src python3 -m local_etl.cli --data-dir data all --transactions-mb 1 --applications-mb 1 --streaming-mb 1
```

Полный объем по ТЗ:

```bash
make all
```

Автотесты:

```bash
make test
```

# Local ETL Final Homework

Локальная реализация итогового ДЗ по модулю 4 ETL. Проект повторяет требования PDF, но не использует Yandex Cloud: облачные сервисы заменены локальными каталогами, PySpark jobs, Docker Kafka и Streamlit.

## Структура

- `src/local_etl/` - генерация данных, локальный transfer, CLI.
- `jobs/` - PySpark batch, JSON flattening и Kafka streaming jobs.
- `dags/` - Airflow DAG для локального оркестрационного сценария.
- `sql/` - YQL/SQL-скрипты для YDB, Spark SQL и dashboard-запросов.
- `dashboard/` - локальная замена DataLens на Streamlit.
- `tests/` - unit и integration tests.
- `REPORT.md` - отчет по выполнению заданий.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Если зависимости уже установлены глобально, можно запускать без venv.

## Быстрый запуск на малых объемах

```bash
PYTHONPATH=src python3 -m local_etl.cli --data-dir data all \
  --transactions-mb 1 \
  --applications-mb 1 \
  --streaming-mb 1
```

## Запуск с объемами из ТЗ

```bash
make all
```

Команда создаст:

- `data/source/transactions_v2.csv` размером не менее 30 MB;
- `data/source/applications.csv` размером не менее 50 MB;
- `data/source/loan_events.jsonl` размером не менее 20 MB;
- `data/object_storage/dataset=transactions_v2/dt=2026-05-01/part-00000.parquet`;
- `data/mart/applications_summary/`;
- `data/mart/loan_events_flat/`.

## Kafka-вариант задания 3

```bash
make kafka-up
make kafka-produce
make kafka-stream
make kafka-down
```

`make stream` выполняет тот же flattening локально из JSONL и подходит для офлайн-проверки без Docker.

## Dashboard

```bash
make dashboard
```

Откроется Streamlit dashboard по адресу, который выведет команда. (http://localhost:8502)

## Airflow

DAG расположен в `dags/local_etl_final_hw_dag.py`. Для локального Airflow задайте:

```bash
export LOCAL_ETL_PROJECT_ROOT=$PWD
export LOCAL_ETL_DATA_DIR=$PWD/data
```

Затем подключите каталог `dags/` к Airflow и запустите DAG `local_etl_final_hw`.

## Проверка

```bash
make test
```

Тесты включают запуск PySpark jobs на малых данных.

#!/usr/bin/env bash
set -euo pipefail

RAW_HDFS_DIR="/data-lake/raw/velo_lyon/demo-mr1"
OUTPUT_HDFS_DIR="/data-lake/processed/load_metrics_demo"

docker cp data/samples/mr1/input.jsonl velo-namenode:/tmp/mr1_input.jsonl
docker cp jobs/mr1/mapper.py velo-namenode:/tmp/mr1_mapper.py
docker cp jobs/mr1/reducer.py velo-namenode:/tmp/mr1_reducer.py

docker-compose exec -T namenode su -s /bin/bash hadoop -c "
  export HADOOP_HOME=/opt/hadoop
  export PATH=/opt/hadoop/bin:/opt/hadoop/sbin:/usr/bin:/bin

  hdfs dfs -mkdir -p ${RAW_HDFS_DIR}
  hdfs dfs -put -f /tmp/mr1_input.jsonl ${RAW_HDFS_DIR}/input.jsonl

  hdfs dfs -rm -r -f ${OUTPUT_HDFS_DIR} >/dev/null 2>&1 || true

  hadoop jar /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.4.3.jar \
    -D mapreduce.framework.name=local \
    -D mapreduce.job.reduces=1 \
    -input ${RAW_HDFS_DIR}/input.jsonl \
    -output ${OUTPUT_HDFS_DIR} \
    -mapper 'python3 mr1_mapper.py' \
    -file /tmp/mr1_mapper.py \
    -reducer 'python3 mr1_reducer.py' \
    -file /tmp/mr1_reducer.py

  echo
  hdfs dfs -cat ${OUTPUT_HDFS_DIR}/part-00000
"

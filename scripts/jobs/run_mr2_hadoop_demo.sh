#!/usr/bin/env bash
set -euo pipefail

RAW_HDFS_DIR="/data-lake/raw/velo_lyon/demo-mr2"
OUTPUT_HDFS_DIR="/data-lake/processed/anomalies_demo"

docker cp data/samples/mr2/input.jsonl velo-namenode:/tmp/mr2_input.jsonl
docker cp jobs/mr2/mapper.py velo-namenode:/tmp/mr2_mapper.py
docker cp jobs/mr2/reducer.py velo-namenode:/tmp/mr2_reducer.py

docker-compose exec -T namenode su -s /bin/bash hadoop -c "
  export HADOOP_HOME=/opt/hadoop
  export PATH=/opt/hadoop/bin:/opt/hadoop/sbin:/usr/bin:/bin

  hdfs dfs -mkdir -p ${RAW_HDFS_DIR}
  hdfs dfs -put -f /tmp/mr2_input.jsonl ${RAW_HDFS_DIR}/input.jsonl

  hdfs dfs -rm -r -f ${OUTPUT_HDFS_DIR} >/dev/null 2>&1 || true

  hadoop jar /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.4.3.jar \
    -D mapreduce.framework.name=local \
    -D mapreduce.job.reduces=1 \
    -cmdenv MR2_REFERENCE_TS=1777982400 \
    -cmdenv MR2_ZERO_BIKES_THRESHOLD_SEC=7200 \
    -input ${RAW_HDFS_DIR}/input.jsonl \
    -output ${OUTPUT_HDFS_DIR} \
    -mapper 'python3 mr2_mapper.py' \
    -file /tmp/mr2_mapper.py \
    -reducer 'python3 mr2_reducer.py' \
    -file /tmp/mr2_reducer.py

  echo
  hdfs dfs -cat ${OUTPUT_HDFS_DIR}/part-00000
"

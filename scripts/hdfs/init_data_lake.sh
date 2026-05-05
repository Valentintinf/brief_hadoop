#!/usr/bin/env bash
set -euo pipefail

docker-compose exec -T namenode su -s /bin/bash hadoop -c '
  export HADOOP_HOME=/opt/hadoop
  export PATH=/opt/hadoop/bin:/opt/hadoop/sbin:/usr/bin:/bin

  echo "Creation de l'\''arborescence HDFS du data lake..."
  hdfs dfs -mkdir -p /data-lake/raw
  hdfs dfs -mkdir -p /data-lake/processed
  hdfs dfs -mkdir -p /data-lake/analytics

  echo
  echo "Inventaire courant :"
  hdfs dfs -ls -R /data-lake
'

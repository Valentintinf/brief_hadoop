#!/usr/bin/env bash
set -euo pipefail

export HADOOP_HOME="${HADOOP_HOME:-/opt/hadoop}"
export PATH="${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}"

mkdir -p /data/hdfs/datanode
chown -R hadoop:users /data/hdfs/datanode

echo "Waiting for NameNode..."
until su -s /bin/bash hadoop -c "export HADOOP_HOME='${HADOOP_HOME}'; export PATH='${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}'; hdfs dfsadmin -report" >/dev/null 2>&1; do
  sleep 3
done

echo "Starting DataNode..."
exec su -s /bin/bash hadoop -c "export HADOOP_HOME='${HADOOP_HOME}'; export PATH='${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}'; hdfs datanode"

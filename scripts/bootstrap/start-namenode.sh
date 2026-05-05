#!/usr/bin/env bash
set -euo pipefail

export HADOOP_HOME="${HADOOP_HOME:-/opt/hadoop}"
export PATH="${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}"

mkdir -p /data/hdfs/namenode
chown -R hadoop:users /data/hdfs/namenode

if [ ! -f /data/hdfs/namenode/current/VERSION ]; then
  echo "Formatting NameNode..."
  su -s /bin/bash hadoop -c "export HADOOP_HOME='${HADOOP_HOME}'; export PATH='${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}'; hdfs namenode -format -force -nonInteractive"
fi

echo "Starting NameNode..."
exec su -s /bin/bash hadoop -c "export HADOOP_HOME='${HADOOP_HOME}'; export PATH='${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}'; hdfs namenode"

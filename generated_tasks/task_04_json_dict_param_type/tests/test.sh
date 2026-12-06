#!/bin/bash
set -e
mkdir -p /logs/verifier
cp /tests/test_feature.py /app/tests/test_feature.py
if pytest /app/tests/test_feature.py /app/tests/test_basic.py -q; then
  echo "1.0" > /logs/verifier/reward.txt
else
  echo "0.0" > /logs/verifier/reward.txt
  exit 1
fi

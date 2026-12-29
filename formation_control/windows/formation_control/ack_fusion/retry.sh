set -e
while kill -0 3906 2>/dev/null; do sleep 2; done
export ROUTE=random
bash trial.sh || { sleep 3; CENTER=1 bash trial.sh; }

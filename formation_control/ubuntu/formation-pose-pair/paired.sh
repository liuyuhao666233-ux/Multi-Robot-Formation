bash compile.sh || exit 1
while ! grep -q ^done ../formation-pose/pose.log; do sleep 2; done
bash batch.sh 60 200 200 60

export ROUTE=random
for SEED in 41 42 43;do
 for GUARD in 1 0;do
 export GUARD SEED
 echo "$GUARD $SEED"
 bash test.sh
 echo "exit=$?"
 sleep 2
 done
done

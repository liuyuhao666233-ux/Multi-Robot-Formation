for DELAY in .15 .30; do
 for H in 0 .27 .25 wide; do
 D=1.5
 if [ "$H" = wide ];then H=0; D=1.6755; fi
 export H D DELAY
 echo "$DELAY $H $D"
 bash test.sh
 echo exit=$?
 sleep 2
 done
done

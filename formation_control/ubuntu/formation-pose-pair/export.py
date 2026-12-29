import csv,subprocess
s=subprocess.check_output(['python3','report.py'],text=True)
print(s)
rows=[r.split() for r in s.splitlines()]
assert len(rows)==8
with open('frequency.csv','w') as f:
 w=csv.writer(f)
 w.writerow('run target_hz min_pub_hz max_pub_hz fresh_pose_hz switch_mae_cm min_coverage_m mae_cm peak_cm tail_mae_cm'.split())
 w.writerows(rows)

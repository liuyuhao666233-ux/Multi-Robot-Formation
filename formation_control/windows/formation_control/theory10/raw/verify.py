from fault import Fault
import statistics
a,b=Fault(41),Fault(41)
assert a.poll(0) is None
errors=[a.noise(1)-1 for _ in range(50000)]
assert abs(statistics.mean(errors))<.0003 and abs(statistics.stdev(errors)-.015)<.00025
for i in range(10000):
    for f in a,b:f.send(i,i)
    assert a.poll(i+.149) is None
    assert a.poll(i+.15)==b.poll(i+.15)
assert 1800<a.dropped<2200 and a.sent==10000
print('std, drops, timing, independence OK',statistics.stdev(errors),a.dropped)

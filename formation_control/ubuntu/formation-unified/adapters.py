from math import tan,isfinite

def twist_values(speed,steering,wheelbase):
    if not all(map(isfinite,(speed,steering,wheelbase))) or wheelbase<=0: return 0.,0.
    return float(speed),speed*tan(steering)/wheelbase

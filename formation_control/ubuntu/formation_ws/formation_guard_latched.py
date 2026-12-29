"""Simulation-only latched predictive stop. Conservative candidate, not certified."""
from formation_v2 import predicted_min, separation
class PredictiveStop:
    def __init__(self, threshold=1.12, release=1.22, clear_samples=5):
        self.threshold=threshold
        self.release=release
        self.clear_samples=clear_samples
        self.latched=False
        self.safe_count=0
    def step(self,poses,commands):
        d=predicted_min(poses,commands)
        if d<self.threshold:
            self.latched=True
            self.safe_count=0
        elif self.latched:
            if d>=self.release and separation(poses)>=self.release:
                self.safe_count+=1
                if self.safe_count>=self.clear_samples:self.latched=False
            else:self.safe_count=0
        return ([(0.,0.)]*len(commands),0.,d) if self.latched else (commands,1.,d)

"""Full-beam shared scan integration, including explicit no-return free rays."""
from shared_grid import *
class FullGrid(Grid):
    def observe_beams(self,p,beams,i):
        self.sources.add(i);a=cell(p.x,p.y)
        for x,y,hit in beams:
            dx,dy=rotate(x,y,p.yaw);b=cell(p.x+dx,p.y+dy)
            cells=line(a,b)
            self.free.update(c for c in (cells[:-1] if hit else cells) if inside(c))
            if hit and inside(b):self.hits.add(b)

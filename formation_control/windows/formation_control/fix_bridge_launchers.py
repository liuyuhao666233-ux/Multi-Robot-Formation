"""Replace ros2 CLI wrapper with direct executable to avoid orphan children."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
for p in sorted(root.glob("run*demo.sh")):
    s=p.read_text()
    old="ros2 run ros_gz_bridge parameter_bridge"
    if old not in s: continue
    backup=p.with_suffix(".sh.pre_bridge_fix")
    if not backup.exists():shutil.copy2(p,backup)
    p.write_text(s.replace(old,"/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge"))
    print("Patched",p.name)

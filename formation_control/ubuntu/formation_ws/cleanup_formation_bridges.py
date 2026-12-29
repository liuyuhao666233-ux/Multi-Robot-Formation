"""Clean only orphaned bridge processes belonging to the isolated formation demo."""
import os, pathlib, signal, fcntl, time
root=pathlib.Path(__file__).resolve().parent
with (root/".run.lock").open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    targets=[]
    for p in pathlib.Path("/proc").iterdir():
        if not p.name.isdigit():continue
        try:
            cmd=(p/"cmdline").read_bytes().split(b"\0")
            env=(p/"environ").read_bytes().split(b"\0")
            status=(p/"status").read_text()
            if (cmd and cmd[0].endswith(b"/parameter_bridge") and
                b"ROS_DOMAIN_ID=73" in env and b"IGN_PARTITION=formation_demo_73" in env and
                any(x.startswith(b"/car1/cmd_vel@") for x in cmd) and
                any(x.startswith(b"/car3/odom@") for x in cmd) and
                any(x.split()==["PPid:","1"] for x in status.splitlines())):
                targets.append(int(p.name))
        except (OSError,PermissionError):pass
    print("Formation orphan bridges:",targets,flush=True)
    for pid in targets:
        try:os.kill(pid,signal.SIGTERM)
        except ProcessLookupError:pass
    time.sleep(1)
    for pid in targets:
        p=pathlib.Path(f"/proc/{pid}/status")
        if p.exists():
            try:
                print(pid,next(x for x in p.read_text().splitlines() if x.startswith("State:")))
            except OSError:pass

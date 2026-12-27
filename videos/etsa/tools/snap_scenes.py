import json, subprocess, sys
T = json.load(open("tools/timing.json"))["scenes"]
ids = sys.argv[1].split(",")
frac = float(sys.argv[2]) if len(sys.argv) > 2 else .55
out = sys.argv[3] if len(sys.argv) > 3 else "renders/snap_ep9"
ts = []
for sid in ids:
    st, du = T[sid]; ts.append(round(st + min(du - .5, du * frac + .2), 2))
cmd = ["node", "/home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs", "snapshot", "--at", ",".join(str(t) for t in ts), "--output", out]
print(" ".join(cmd)); r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-800:])

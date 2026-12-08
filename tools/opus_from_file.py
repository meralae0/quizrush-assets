# Usage: python3 tools/opus_from_file.py <tool-result file> <key> <out.wav>
import sys, json, re, base64, subprocess, importlib.util, os
spec = importlib.util.spec_from_file_location('oc', os.path.join(os.path.dirname(__file__), 'opus_collect.py'))
src = open(spec.origin).read().split("if len(sys.argv)>1:")[0]
ns = {}; exec(compile(src.replace("for f in glob.glob","for f in []+glob.glob"), 'oc', 'exec'), ns)
t = open(sys.argv[1]).read()
try: t = json.loads(t)[0]['text']
except Exception: pass
m = re.search(r"QRC\|" + sys.argv[2] + r"\|0\|([A-Za-z0-9+/=]*)\|END", t)
raw = base64.b64decode(m.group(1)); tmp = '/tmp/' + sys.argv[2] + '.opus'
ns['mux'](raw, tmp)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', sys.argv[3]], check=True)
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', sys.argv[3]], capture_output=True, text=True).stdout)

"""Exercise saved rule reconciliation and the actual live tick while media plays."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parent
code=(root.parent/'src/video_control.h').read_text()
def section(start,end):
    a=code.index(start);return code[a:code.index(end,a)]
include=root/'loop_under_test.inc'
try:
    include.write_text(section('    void sync_scene_membership(','    void enter(')+
                       section('    void tick(const MAVideoCue &cue)', '\n};\nstatic MAVideoEngine'))
    with tempfile.TemporaryDirectory() as temp:
        binary=str(Path(temp)/'loop_test')
        subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',
                        str(root/'loop_update_test.cpp'),'-o',binary],check=True)
        env=dict(os.environ);env.setdefault('ASAN_OPTIONS','detect_leaks=0')
        subprocess.run([binary],check=True,env=env)
finally:include.unlink(missing_ok=True)
print('PASS: live Loop enable/disable, no playback reset, draft isolation, paused/stopped states, VLC fallback, inactive collection and inactive pilot')

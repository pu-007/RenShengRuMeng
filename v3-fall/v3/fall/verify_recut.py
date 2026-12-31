"""Check the actual AAC and H.264 streams, including the two-frame click handle."""
import json
from pathlib import Path
import sys

import numpy as np
import verify
from verify import spec, stereo

OUT = Path('out/recut')
verify.OUT = OUT
verify.STILLS = OUT / 'frames'
verify.STILLS.mkdir(exist_ok=True)


def mae(left, right):
    return round(float(np.abs(left - right).mean()), 4)


ref = str(Path(sys.argv[1]).resolve().with_suffix(''))
report = {name: spec(name, count) for name, count in [('opening',780), ('opening-review',780), ('join',300)]}
o = verify.video('opening',780)
r = verify.video('opening-review',780)
j = verify.video('join',300)
s = verify.video(ref,300)
a = stereo('opening')
b = stereo('join')
assert np.array_equal(a, stereo('opening-review'))
assert mae(o,r) < 1.5
assert mae(j[:120],o[639:759]) < 1.5
assert mae(j[120:],s[120:]) < 1.5
assert mae(j[119],j[120]) < 2
assert mae(o[779],j[120]) < 2
assert verify.db(a[761*1600:]) < -80
assert verify.db(a[757*1600:759*1600]) > -32
report['luma_mae_320x180'] = {
    'review':mae(o,r), 'join_head':mae(j[:120],o[639:759]), 'join_tail_vs_original_join':mae(j[120:],s[120:]),
    'f119_to_f120':mae(j[119],j[120]), 'original_f119_to_f120':mae(s[119],s[120]), 'f779_to_swarm':mae(o[779],j[120]),
}
report['opening_two_frame_rms_dbfs'] = {f:verify.db(a[f*1600:(f+2)*1600]) for f in [195,240,300,360,405,451,455,465,529,533,600,690,757,761]}
report['join_50ms_rms_dbfs'] = {str(t):verify.db(b[round(t*48000):round(t*48000)+2400]) for t in [3.94,4,4.64,6]}
report['join_tail_audio_correlation'] = float(np.corrcoef(b[192000:480000].ravel(),stereo(ref)[192000:480000].ravel())[0,1])
verify.stills('opening',[18,34,65,99,126,174,218,278,345,394,406,419,424,433,441,450,455,458,464,465,500,531,576,599,646,689,690,732,757,758,759,779])
verify.stills('join',[0,58,118,119,120,121,125,139,178,180,202,299])
result = json.dumps(report, indent=2)
(OUT/'verification.json').write_text(result+'\n')
print(result)

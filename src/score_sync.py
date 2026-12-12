"""The melody sets the type. All blinking shares one percussion clock."""
import json
from pathlib import Path
from math import floor
from timeline import FPS

_here=Path(__file__).resolve().parent
_marks=_here.parent/'work'/'score_cues.json'
if not _marks.is_file():
    _marks=_here/'score_cues.json'
score=json.loads(_marks.read_text(encoding='utf-8'))
SR=score['sr']
notes=[(n/SR,k,p,g) for n,k,p,g in score['events']]
def frame(t):
    return int(floor(t*FPS+.5))
def at(t):
    return frame(t)/FPS


# The bass drum marks the downbeats in the long shadows and sunrise scenes.
# The 878 Hz tap then carries the same beat under the return to the display.
# Use exact integer note-on samples for the downbeats and subdivisions.
# The double at sunrise is one attack. Never derive the period from the lead.
from math import gcd
DOWNBEATS=sorted({n for n,k,p,g in score['events'] if k=='hit' and 185*SR<=n<=230*SR})
TAPS=[n for n,k,p,g in score['events'] if k=='tick' and p==878]
assert len(DOWNBEATS)>3
ANCHOR=DOWNBEATS[-1]
PERIOD=gcd(*(b-a for a,b in zip(DOWNBEATS,DOWNBEATS[1:])))
# Guard against any future change of arrangement or quantisation that moves
# the softer taps relative to the drum. Silent passages keep the same phase.
assert SR//2<=PERIOD<=SR*2 and (PERIOD*FPS)%(2*SR)==0
assert all((n-ANCHOR)%PERIOD==0 for n in TAPS)
assert all(b-a==PERIOD for a,b in zip(TAPS,TAPS[1:]) if 231*SR<=a<252*SR)
def beat_phase(f):
    return ((f*SR-ANCHOR*FPS)%(PERIOD*FPS))/(PERIOD*FPS)
def drum_on(f):
    return beat_phase(f)<.5

# Select a single foreground voice in the score. The lower octave, soft
# metronome below the melody and trailing clicks never repeat a glyph.
def text_line(start,end,kind):
    return tuple(at(t) for t,k,p,g in notes if start<=t<end and
          ((kind=='question' and ((k=='key' and g>.13) or (k=='tick' and p==476.))) or
           (kind=='no' and (k=='key' or (k=='tick' and p==354.))) or
           (kind=='answer' and ((k=='key' and g>.13) or (k=='tick' and p<=300.)))))
QUESTION=text_line(9,13,'question')
BEATS=(text_line(253,255,'no'),text_line(258,265,'answer'))
assert tuple(map(len,(QUESTION,*BEATS)))==(7,3,13)

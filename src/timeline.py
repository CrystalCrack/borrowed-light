"""Seconds are presentation time. Camera cues are evaluated continuously,
not stretched rendered frames. All music and typography use the final clock."""
FPS=24
LENGTH=291
# start and end of a camera phrase, seconds added to that phrase
RETIMES=((110.,118.,4.),(134.,138.,2.),(138.,146.,3.),(146.,156.,3.),
         (156.,166.,4.),(166.,172.,2.),(194.,216.,-5.),(234.,238.,2.),(256.,269.,4.))
def runtime(x):
    result=x
    for a,b,delta in RETIMES:
        if x<=a:break
        u=min(1.,(x-a)/(b-a))
        result+=delta*u*u*(3.-2.*u)
    return result
def camera(now):
    if now<=110:return now
    if now>=288:return now-19
    lo=now-20;hi=now
    for i in range(29):
        mid=(lo+hi)/2
        if runtime(mid)<now:lo=mid
        else:hi=mid
    return round(hi,6)
# Staggered bilingual cues. Hold the first clause before revealing the second.
MEMORY={'mem1':147.88,'mem2':160.44,'mem3':175.24}
CUES=[
(9.,22.,'q'),(29.,36.45,'film'),(40.,46.6,'never'),(48.,55.,'sea'),
(60.,68.3,'tree'),(76.1,81.75,'sun'),(82.2,86.05,'dark'),
(110.2,119.4,'read'),(125.7,131.,'distance'),(132.,139.25,'hand'),
(143.75,153.6,'mem1'),(156.1,166.65,'mem2'),(169.24,180.34,'mem3'),
(186.6,195.2,'shadows'),(196.8,204.5,'follow'),(235.,243.5,'mine'),
(248.4,272.84,'reply'),(274.,280.6,'dedicate'),(281.64,287.6,'end')]

# -*- coding: utf-8 -*-
"""ad_test.py - render a few individual frames with make_ad.render_frame for layout checks."""
import sys, os, importlib.util, time
spec = importlib.util.spec_from_file_location('make_ad', r'D:\Projects\evacuator-24\tools\make_ad.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ims = m.load_images()
times = [float(x) for x in (sys.argv[1:] or ['0.4', '2.0', '4.0', '5.8', '7.5', '9.0', '10.6', '12.4', '14.0', '15.6', '17.2', '19.5', '23.0', '26.0', '30.0', '31.2', '36.0', '39.5'])]
out = os.path.join(m.AD, 'check')
os.makedirs(out, exist_ok=True)
t0 = time.time()
for t in times:
    fr = m.render_frame(t, ims)
    p = os.path.join(out, 'test_%05.2f.jpg' % t)
    fr.save(p, quality=90)
    print('TEST', t, p, flush=True)
print('TEST_DONE', round(time.time() - t0, 2), 's for', len(times))

"""the four of them: what is particular to each face"""
LENS = {
  'josie': dict(seed=5, tone=(1.045, 1.01, 1.03), sat=.74, lip='#b8756a', lipmix=.80, freckles=70, blush=.32, tired=.10, lid=.08, liner=.50, moles=2, brow=dict(c='#38231a', thick=.82, dense=1.0, long=1.0, lift=.0012, arch=.0010, ink=.74, under=.42)),
  'tess': dict(seed=9, tone=(1.06, 1.03, 1.04), sat=.74, lash=dict(full=.85, long=.92, liner=.8), lip='#bd7c6c', lipmix=.72, freckles=420, blush=.36, tired=.10, lid=.07, liner=.32, moles=3, brow=dict(c='#7a5a38', thick=.90, dense=.95, long=1.0, lift=.0006, arch=.0014, ink=.72, under=.50)),
  'zach': dict(seed=13, sat=.82, lash=dict(full=.8, long=.72, liner=.35), lip='#b57a69', lipmix=.62, freckles=24, blush=.26, tired=.20, lid=.10, liner=.26, beard=.16, moles=4, clean=1., brow=dict(c='#241711', thick=1.22, dense=1.35, long=1.2, lift=-.0010, arch=.0, ink=.92, under=.55, **{'from': 'eyebrow002'})),
  'dell': dict(seed=17, sat=.86, lash=dict(full=.5, long=.5, liner=.2), bald=1, lip='#a86f62', lipmix=.55, freckles=20, spots=46, blush=.50, tired=.28, lid=.16, liner=.20, beard=.22, moles=5, age=1., clean=.55, brow=dict(c='#8b857b', thick=1.35, dense=1.25, long=1.7, lift=.0, arch=.0, ink=.70, under=.35, **{'from': 'eyebrow002'})),
}

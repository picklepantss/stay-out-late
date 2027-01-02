// Who is who: the four of them, and everybody at the camp. only what somebody is; how they look is in their files, what they do is in the scenes
export const BOYS = new Set('zach dell troy mitch dex ray gus luke howard fitz dad'.split(' ')), boy = w => BOYS.has(w);
// what is not written down for somebody is what Zach does, or Tess
export const of = (T, w) => T[w] || T[boy(w) ? 'zach' : 'tess'];
// eyes: lighter, darker, the rim
export const IRIS = { josie: ['#94602f', '#53301a', '#1c0f0a'], tess: ['#8aa39a', '#4c6e70', '#1c2c30'], zach: ['#93794a', '#5a4729', '#1f170d'], dell: ['#93a9b3', '#5d7684', '#26343c'],
  troy: ['#9db9c6', '#5c8297', '#1f343f'], mitch: ['#98935f', '#5c5a36', '#23210f'], dex: ['#6b4327', '#3a2214', '#150b07'], ray: ['#8d8a66', '#575a42', '#202317'], gus: ['#7d5531', '#48301b', '#1a0f08'], luke: ['#9aa7a6', '#617478', '#26333a'], howard: ['#8e6b40', '#553d22', '#1d130a'], fitz: ['#7a4e2b', '#432816', '#170d07'], dad: ['#8a6a42', '#55402a', '#1e150e'],
  paige: ['#9cbfae', '#55877c', '#1d3a36'], kim: ['#704a2c', '#3c2515', '#140b07'], wren: ['#a7aeb0', '#68757b', '#262e33'], amy: ['#8a6237', '#52351d', '#1a0f08'], dana: ['#8f7a47', '#564828', '#1e180c'], tina: ['#6d452a', '#3a2314', '#140b07'] };
// a number of one's own, so that nobody blinks or breathes together with somebody else
export const seed = w => ({ josie: 1, tess: 2, zach: 3, dell: 4 }[w] || 5 + [...w].reduce((a, c) => (a * 7 + c.charCodeAt(0)) % 61, 3) * .37);

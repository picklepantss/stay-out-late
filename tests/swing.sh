timeout 100 node tests/shot.mjs 640 480 \
 a "G.put(-3.45,10.2,Math.PI,Math.PI);G.interact('swing');await new Promise(r=>{let n=0;const f=()=>{G.step(.033);if(G.cine==='swing'&&n++>200)r();else setTimeout(f,16)};f()});G.cl=()=>{G.cine='x';const p=G.J.root.position;G.cam.fov=60;G.cam.position.set(p.x+1.35,1.1,p.z-.45);G.cam.lookAt(p.x,1.0,p.z-.05);G.cam.updateProjectionMatrix()};G.swing.a=-.3;G.swing.v=.1;G.run(.1);G.cl()" \
 b "G.run(.65);G.cl();return G.swing.a" c "G.run(.75);G.cl();return G.swing.a" d "G.cam.position.x-=1.1;G.cam.position.z-=1.3;G.cam.position.y=1.5;G.cam.lookAt(G.J.root.position.x,1.1,G.J.root.position.z)"
python3 /tmp/sheet.py /tmp/o.png a b c d

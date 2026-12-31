timeout 100 node tests/shot.mjs 640 480 \
 walkie "G.put(2.4,4.6,Math.PI,Math.PI);G.P.locked=true;G.J.walkie.visible=true;G.P.st.hold='walkie';G.P.st.busy=true;G.P.closeUp=true;G.busy=1;G.swingCam(G.P.yaw-2.45);G.J.talk=3;G.run(2.5)" \
 walkie2 "G.cine='x';const p=G.J.root.position;G.cam.fov=30;G.cam.position.set(p.x-1.1,1.6,p.z-.5);G.cam.lookAt(p.x,1.42,p.z-.1);G.cam.updateProjectionMatrix()" \
 sit "G.P.closeUp=false;G.P.st.hold=null;G.J.walkie.visible=false;G.busy=0;G.put(-3.45,10.2,Math.PI,Math.PI);G.interact('swing');await new Promise(r=>{let n=0;const f=()=>{G.step(.033);if(G.cine==='swing'&&n++>150)r();else setTimeout(f,16)};f()});G.cineT=1" \
 sit2 "G.run(2);G.cineT=13" sit3 "G.run(1.5);G.cineT=25" sit4 "G.cine='x';const p=G.W.node.swingB.position;G.cam.fov=38;G.cam.position.set(p.x+2.7,1.2,p.z-.9);G.cam.lookAt(p.x,.95,p.z);G.cam.updateProjectionMatrix()"
python3 /tmp/sheet.py /tmp/o.png walkie walkie2 sit sit2 sit3 sit4

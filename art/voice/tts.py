import json,subprocess,sys,re,base64,time
def post(url,body,out=None,t=120):
    for k in range(7):
        a=['curl','-sS','-m',str(t),url,'-H','Content-Type: application/json','--data-binary','@-','-w','\n%{http_code}']+(['-o',out] if out else [])
        r=subprocess.run(a,input=json.dumps(body).encode(),capture_output=True); o=r.stdout.decode(errors='replace').strip(); code=o.split('\n')[-1]
        if code=='200': return o[:-4]
        body_=o+(open(out,'rb').read()[:600].decode(errors='replace') if out else '')
        if code in('401','403') or code=='402' and 'in_flight' not in body_: break
        time.sleep(3*(k+1))
    raise SystemExit(f'{code} {o[:400]} {open(out,"rb").read()[:400] if out else ""} {r.stderr.decode()[:200]}')
def tts(text,voice,how,out,model='google/gemini-3.8-flash-tts'):
    b={'model':model,'input':text,'voice':voice,'response_format':'pcm'}
    if how: b['instructions']=how
    post('https://openrouter.ai/api/v1/audio/speech',b,out)
def wav(pcm,w): subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','24000','-ac','1','-i',pcm,w],check=True)
def hear(w,q,model='google/gemini-3.8-flash'):
    b=post('https://openrouter.ai/api/v1/chat/completions',{'model':model,'temperature':0,'max_tokens':900,'reasoning':{'effort':'low'},'response_format':{'type':'json_object'},'messages':[{'role':'user','content':[{'type':'text','text':q},{'type':'input_audio','input_audio':{'data':base64.b64encode(open(w,'rb').read()).decode(),'format':'wav'}}]}]})
    c=json.loads(b)['choices'][0]['message']['content']; return json.loads(re.sub(r'^```(json)?|```$','',c.strip()))

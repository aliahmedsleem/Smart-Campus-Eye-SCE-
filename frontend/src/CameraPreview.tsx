import {useEffect,useRef,useState} from 'react';
type Face={box:number[];confidence:number;sharpness:number;brightness:number;quality_ok:boolean;contrast?:number;quality_issues?:string[]};
type Result={faces:Face[];inference_ms:number};
export default function CameraPreview({token}:{token:string}){
 const video=useRef<HTMLVideoElement>(null),stream=useRef<MediaStream|null>(null),generation=useRef(0),abort=useRef<AbortController|null>(null);
 const [status,setStatus]=useState('Stopped'),[result,setResult]=useState<Result|null>(null),[fps,setFps]=useState(0),[latency,setLatency]=useState(0),[active,setActive]=useState(false),[ratio,setRatio]=useState(16/9),[encode,setEncode]=useState(0),[cycle,setCycle]=useState(0),[stable,setStable]=useState(0);
 function release(){generation.current++;abort.current?.abort();stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;if(video.current)video.current.srcObject=null;}
 function stop(){release();setActive(false);setStatus('Stopped');setResult(null);setFps(0);setLatency(0);setEncode(0);setCycle(0);setStable(0);}
 useEffect(()=>()=>release(),[]);
 async function start(){stop();const id=++generation.current;setStatus('Requesting permission');try{
 if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera requires localhost or HTTPS');
 const media=await navigator.mediaDevices.getUserMedia({audio:false,video:{width:{ideal:1280},height:{ideal:720},frameRate:{ideal:30,max:30}}});
 if(id!==generation.current){media.getTracks().forEach(t=>t.stop());return;}
 stream.current=media;if(video.current)video.current.srcObject=media;
 media.getVideoTracks()[0].onended=()=>{if(id===generation.current)stop();};
 setActive(true);setStatus('Preview active');
 }catch(e){if(id===generation.current){stop();setStatus((e as Error).message);}}}
 useEffect(()=>{
 if(!active)return;
 let cancelled=false;let timer:number;const controller=new AbortController();abort.current=controller;
 const canvas=document.createElement('canvas');const ctx=canvas.getContext('2d');let last=0;let samples:number[]=[];let failed=false;let streak=0;
 async function tick(){
 if(cancelled)return;
 const v=video.current;const began=performance.now();
 try{
 if(v&&ctx&&v.readyState>=2&&v.videoWidth){
 const scale=Math.min(1,640/Math.max(v.videoWidth,v.videoHeight));
 const w=Math.round(v.videoWidth*scale),h=Math.round(v.videoHeight*scale);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
 ctx.drawImage(v,0,0,canvas.width,canvas.height);
 const blob=await new Promise<Blob|null>(resolve=>canvas.toBlob(resolve,'image/jpeg',.8));
 if(cancelled)return;
 if(!blob)throw Error('Frame encoding failed');
 const start=performance.now();setEncode(Math.round(start-began));
 const response=await fetch('/api/ai/detect',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'image/jpeg'},body:blob,signal:controller.signal});
 if(!response.ok)throw Error('Detection unavailable ('+response.status+')');
 const data:Result=await response.json();if(cancelled)return;
 const now=performance.now();streak=data.faces.length===1&&data.faces[0].quality_ok?Math.min(5,streak+1):0;setStable(streak);setResult(data);setLatency(Math.round(now-start));if(last){samples.push(now-last);if(samples.length>20)samples.shift();setFps(1000*samples.length/samples.reduce((a,b)=>a+b,0));}last=now;setCycle(Math.round(now-began));failed=false;setStatus('Analysis active');
 }
 }catch(e){if(!cancelled){setResult(null);setFps(0);setLatency(0);last=0;samples=[];streak=0;setStable(0);failed=true;setStatus((e as Error).message);}}
 if(!cancelled)timer=window.setTimeout(tick,failed?1000:Math.max(0,67-(performance.now()-began)));
 }
 void tick();return()=>{cancelled=true;controller.abort();window.clearTimeout(timer);};
 },[active,token]);
 return <section className="sce-panel" style={{marginTop:20}}><h2>Live face localization</h2><p>Start only with consent. Sampled frames are sent to the local backend for detection; no identity matching or recording.</p><div style={{position:'relative',width:'100%',maxWidth:960,aspectRatio:ratio,background:'#090f1b',borderRadius:12,overflow:'hidden'}}><video ref={video} autoPlay muted playsInline onLoadedMetadata={()=>{const v=video.current;if(v?.videoHeight)setRatio(v.videoWidth/v.videoHeight)}} style={{width:'100%',height:'100%',display:'block'}}/>{result?.faces.map((f,i)=><div key={i} style={{position:'absolute',left:(f.box[0]*100)+'%',top:(f.box[1]*100)+'%',width:(f.box[2]*100)+'%',height:(f.box[3]*100)+'%',border:'2px solid '+(f.quality_ok?'#4ade80':'#fbbf24'),pointerEvents:'none'}}><span style={{background:'#090f1b',color:'white',fontSize:11}}>{f.quality_ok?'Quality OK':'Improve quality'}</span></div>)}</div><div className="sce-toolbar"><span role="status">{status}</span><button onClick={start} disabled={active}>Start camera</button><button onClick={stop}>Stop camera</button></div><div className="sce-metrics"><article><p>Detected faces</p><strong>{result?.faces.length??'—'}</strong></article><article><p>Analysis FPS</p><strong>{fps.toFixed(1)}</strong></article><article><p>Inference / request</p><strong className="sce-status">{result?result.inference_ms+' / '+latency+' ms':'—'}</strong></article><article><p>Capture + encode / cycle</p><strong>{result?encode+' / '+cycle+' ms':'—'}</strong></article></div>{result&&<p role="status">{result.faces.length!==1?'Position one face in view':stable>=5?'Image quality consistent across five samples':'Checking image quality consistency'} · Liveness not evaluated</p>}{result?.faces.map((f,i)=><p key={i}>Face {i+1}: sharpness {f.sharpness.toFixed(1)} · brightness {f.brightness.toFixed(1)} · detection confidence {(f.confidence*100).toFixed(1)}% · contrast {f.contrast?.toFixed(1)??'—'} · {f.quality_issues?.join(', ')|| (f.quality_ok?'Quality OK':'Improve image quality')}</p>)}</section>;
}

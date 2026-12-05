import {useEffect,useRef,useState} from 'react';
import jsQR from 'jsqr';
export default function QRScanner({disabled,onScan}:{disabled:boolean;onScan:(value:string)=>Promise<void>}){
 const video=useRef<HTMLVideoElement>(null),stream=useRef<MediaStream|null>(null),generation=useRef(0),timer=useRef<number|undefined>(undefined);
 const [active,setActive]=useState(false),[status,setStatus]=useState(''),[pending,setPending]=useState(false);
 function release(){generation.current++;window.clearTimeout(timer.current);stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;if(video.current)video.current.srcObject=null;}
 function stop(){release();setActive(false);setPending(false);}
 useEffect(()=>()=>release(),[]);
 async function start(){stop();const id=++generation.current;setPending(true);setStatus('Requesting camera permission…');try{
 if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera requires HTTPS or localhost');
 const media=await navigator.mediaDevices.getUserMedia({audio:false,video:{width:{ideal:1280},height:{ideal:720},facingMode:{ideal:'environment'}}});
 if(id!==generation.current){media.getTracks().forEach(t=>t.stop());return;}
 stream.current=media;const v=video.current;if(!v)throw Error('Video unavailable');v.srcObject=media;await v.play();if(id!==generation.current)return;
 setPending(false);setActive(true);setStatus('Present the student QR card');
 media.getVideoTracks()[0].onended=()=>{if(id===generation.current){stop();setStatus('Camera disconnected');}};
 const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d',{willReadFrequently:true});if(!ctx)throw Error('Canvas unavailable');
 function tick(){if(id!==generation.current||!v||!ctx)return;try{
 if(v.readyState>=2&&v.videoWidth){const scale=Math.min(1,960/Math.max(v.videoWidth,v.videoHeight));canvas.width=Math.round(v.videoWidth*scale);canvas.height=Math.round(v.videoHeight*scale);ctx.drawImage(v,0,0,canvas.width,canvas.height);const image=ctx.getImageData(0,0,canvas.width,canvas.height);const code=jsQR(image.data,image.width,image.height,{inversionAttempts:'attemptBoth'});
 if(code&&/^SCE1:[A-Za-z0-9_-]{43}$/.test(code.data)){stop();setStatus('Card read. Checking validity…');void onScan(code.data).then(()=>setStatus('Scan complete')).catch(()=>setStatus('Verification failed'));return;}
 if(code)setStatus('Not an SCE student credential');
 }
 timer.current=window.setTimeout(tick,150);
 }catch{stop();setStatus('QR processing failed');}}
 tick();
 }catch(e){if(id===generation.current){stop();setStatus((e as Error).message);}}}
 return <div style={{margin:'16px 0'}}><div className="sce-toolbar"><button type="button" disabled={disabled||active||pending} onClick={start}>Scan student QR</button><button type="button" disabled={!active&&!pending} onClick={stop}>Stop scanner</button><span role="status">{status}</span></div><video ref={video} muted playsInline style={{display:active?'block':'none',width:'100%',maxWidth:480,borderRadius:10}}/><small>Frames are processed locally. A successful scan does not authorize access.</small></div>;
}

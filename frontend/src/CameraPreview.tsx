import {useEffect,useRef,useState} from 'react';
export default function CameraPreview(){
 const video=useRef<HTMLVideoElement>(null),stream=useRef<MediaStream|null>(null),generation=useRef(0);
 const [status,setStatus]=useState('Stopped');
 function stop(){generation.current++;stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;if(video.current)video.current.srcObject=null;setStatus('Stopped');}
 useEffect(()=>()=>{generation.current++;stream.current?.getTracks().forEach(t=>t.stop());},[]);
 async function start(){stop();const id=++generation.current;setStatus('Requesting permission');try{
 if(!navigator.mediaDevices?.getUserMedia)throw new Error('Camera requires localhost or HTTPS');
 const s=await navigator.mediaDevices.getUserMedia({audio:false,video:{width:{ideal:1280},height:{ideal:720},frameRate:{ideal:30,max:30}}});
 if(id!==generation.current){s.getTracks().forEach(t=>t.stop());return;}
 stream.current=s;if(video.current)video.current.srcObject=s;
 s.getVideoTracks()[0].onended=()=>{if(id===generation.current)stop();};setStatus('Preview active');
 }catch(e){if(id===generation.current){stop();setStatus((e as Error).message);}}}
 return <section className="sce-panel" style={{marginTop:20}}><h2>Local camera preview</h2><p>Video stays in this browser. No recording or identity matching.</p><video ref={video} autoPlay muted playsInline style={{width:'100%',maxHeight:440,background:'#090f1b',borderRadius:12}}/><div className="sce-toolbar"><span role="status">{status}</span><button onClick={start}>Start camera</button><button onClick={stop}>Stop camera</button></div></section>;
}

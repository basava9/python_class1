from flask import Flask, request, jsonify, render_template_string
from PIL import Image, UnidentifiedImageError
from io import BytesIO
import base64
import json
import os
import re
import requests

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
MAX_SHAPES = 12
ALLOWED_TYPES = {"box", "sphere", "cylinder", "cone", "torus"}
SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "object_name": {"type": "STRING"},
        "description": {"type": "STRING"},
        "shapes": {"type": "ARRAY", "items": {
            "type": "OBJECT",
            "properties": {
                "type": {"type": "STRING", "enum": ["box", "sphere", "cylinder", "cone", "torus"]},
                "position": {"type": "ARRAY", "items": {"type": "NUMBER"}},
                "dimensions": {"type": "ARRAY", "items": {"type": "NUMBER"}},
                "rotation": {"type": "ARRAY", "items": {"type": "NUMBER"}}
            },
            "required": ["type", "position", "dimensions", "rotation"]
        }}
    },
    "required": ["object_name", "description", "shapes"]
}

HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Air Sketch AI | Creative Intelligence Studio</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#11100e;--panel:#191714;--panel2:#201d19;--line:#393128;--gold:#c8a66b;--gold2:#efd6a2;--text:#f2eee6;--muted:#928a7d;--green:#9bba91;--red:#d48170}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 80% -20%,#473621 0,transparent 38%),var(--bg);color:var(--text);font-family:Manrope,Arial,sans-serif;min-height:100vh}header{height:78px;border-bottom:1px solid #302a22;display:flex;align-items:center;padding:0 34px;justify-content:space-between;background:#131210d9;backdrop-filter:blur(16px)}.brand{display:flex;gap:14px;align-items:center}.mark{width:38px;height:38px;border:1px solid var(--gold);border-radius:12px;display:grid;place-items:center;color:var(--gold2);font-size:20px;box-shadow:0 0 24px #c8a66b18}.brandname{font-size:14px;letter-spacing:.19em;font-weight:700}.subtitle{font-size:10px;color:var(--muted);letter-spacing:.11em;margin-top:4px}.indicators{display:flex;gap:22px;font:10px 'DM Mono',monospace;color:var(--muted);letter-spacing:.08em}.indicator{display:flex;align-items:center;gap:8px}.dot{width:7px;height:7px;background:#594f41;border-radius:100%}.dot.on{background:var(--green);box-shadow:0 0 9px #9bba91a0}.wrap{padding:28px 34px 34px;max-width:1600px;margin:auto}.heading{display:flex;align-items:end;justify-content:space-between;margin-bottom:22px}.eyebrow{font:10px 'DM Mono';letter-spacing:.16em;color:var(--gold);text-transform:uppercase}.heading h1{font-size:25px;margin:8px 0 0;letter-spacing:-.04em;font-weight:600}.hint{font-size:12px;color:var(--muted)}.workspace{display:grid;grid-template-columns:minmax(330px,.82fr) minmax(500px,1.5fr);gap:18px}.panel{background:linear-gradient(145deg,#1d1a16f2,#171512f5);border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:0 18px 55px #0004}.panelhead{height:57px;padding:0 19px;border-bottom:1px solid #332d25;display:flex;align-items:center;justify-content:space-between}.paneltitle{font-size:12px;font-weight:600;letter-spacing:.04em}.micro{font:9px 'DM Mono';letter-spacing:.1em;color:var(--muted)}.camera-stage{position:relative;margin:17px;border-radius:11px;overflow:hidden;background:#0d0c0b;aspect-ratio:4/3;border:1px solid #383026}.camera-stage video,.camera-stage canvas{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scaleX(-1)}#draw{pointer-events:none}.emptycam{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px;color:#777064;font-size:12px;pointer-events:none;background:radial-gradient(ellipse,#25211b,#0c0b0a)}.camicon{font-size:27px;color:var(--gold)}.livebadge{position:absolute;left:12px;top:12px;background:#161410d9;border:1px solid #494032;border-radius:20px;padding:6px 9px;font:9px 'DM Mono';color:var(--muted);z-index:2}.livebadge:before{content:'';display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--red);margin-right:7px}.livebadge.live:before{background:#9bba91;box-shadow:0 0 8px #9bba91}.camerafoot{margin:-4px 18px 15px;padding:11px 12px;background:#211e19;border-radius:8px;color:#a59b8d;font-size:10px;line-height:1.6}.controls{padding:0 18px 17px;display:grid;grid-template-columns:1fr 1fr;gap:9px}.btn{border:1px solid #4b4031;border-radius:8px;padding:11px 12px;background:#25211b;color:var(--text);font:600 10px Manrope;letter-spacing:.03em;cursor:pointer;transition:.2s}.btn:hover{border-color:var(--gold);background:#2c261d}.btn.primary{grid-column:1/-1;background:linear-gradient(110deg,#c5a169,#e0c48f);border:0;color:#18140e;padding:13px}.btn:disabled{opacity:.45;cursor:not-allowed}.rightpanel{min-height:600px;position:relative}.modelarea{position:absolute;inset:57px 0 55px;background:radial-gradient(ellipse at center,#30271a66,transparent 58%)}#three{width:100%;height:100%;display:block}.modelplaceholder{position:absolute;inset:0;display:grid;place-items:center;text-align:center;pointer-events:none}.placeholderinner{max-width:290px}.orb{width:114px;height:114px;border-radius:50%;margin:0 auto 22px;border:1px solid #78613a66;box-shadow:0 0 65px #c8a66b12,inset 0 0 35px #c8a66b0d;display:grid;place-items:center;color:#917a54;font-size:30px}.placeholderinner h3{font-size:14px;font-weight:500;margin:0 0 8px}.placeholderinner p{font-size:11px;color:var(--muted);line-height:1.7;margin:0}.viewtools{position:absolute;right:16px;top:72px;display:flex;gap:7px}.tool{border:1px solid #4a4033;background:#1d1a16d9;border-radius:7px;padding:8px 10px;color:#d5c5a8;cursor:pointer;font:9px 'DM Mono'}.tool:hover{border-color:var(--gold)}.modelcaption{position:absolute;bottom:12px;left:18px;right:18px;display:flex;justify-content:space-between;align-items:center;color:var(--muted);font:9px 'DM Mono';letter-spacing:.07em}.statusbar{margin-top:17px;display:flex;align-items:center;gap:11px;padding:13px 16px;background:#191714;border:1px solid #302a22;border-radius:10px}.statusdot{width:7px;height:7px;border-radius:50%;background:var(--gold)}.statusdot.busy{animation:pulse 1s infinite}.statusdot.error{background:var(--red)}@keyframes pulse{50%{box-shadow:0 0 0 5px #c8a66b22}}#status{font-size:10px;color:#b7ad9e}.statusright{margin-left:auto;font:9px 'DM Mono';color:#71695e}.footer{margin-top:14px;text-align:right;color:#625b51;font:9px 'DM Mono';letter-spacing:.06em}@media(max-width:900px){header{padding:0 18px}.wrap{padding:22px 18px}.workspace{grid-template-columns:1fr}.rightpanel{min-height:470px}.indicators{gap:10px}}@media(max-width:520px){.subtitle{display:none}.indicators{font-size:8px}.heading{display:block}.hint{margin-top:9px}.rightpanel{min-height:390px}}
</style></head><body>
<header><div class="brand"><div class="mark">✳</div><div><div class="brandname">AIR SKETCH AI</div><div class="subtitle">CREATIVE INTELLIGENCE STUDIO</div></div></div><div class="indicators"><div class="indicator"><i class="dot" id="camDot"></i> CAMERA</div><div class="indicator"><i class="dot on"></i> GEMINI READY</div></div></header>
<main class="wrap"><div class="heading"><div><div class="eyebrow">Spatial prototyping / 01</div><h1>Draw in the air. See it take shape.</h1></div><div class="hint">A gesture-driven sketch becomes a 3D study.</div></div>
<div class="workspace"><section class="panel"><div class="panelhead"><span class="paneltitle">01 &nbsp; AIR CANVAS</span><span class="micro" id="handState">HAND TRACKING IDLE</span></div><div class="camera-stage"><video id="video" playsinline muted></video><canvas id="draw"></canvas><div class="emptycam" id="empty"><div class="camicon">⌁</div><span>Camera preview will appear here</span></div><div class="livebadge" id="livebadge">CAMERA OFF</div></div><div class="camerafoot">✦ &nbsp; Show one hand. Raise your index finger to draw; fold it to lift the pen. Keep your palm visible.</div><div class="controls"><button class="btn" id="cameraBtn">Start Camera</button><button class="btn" id="clearBtn">Clear Canvas</button><button class="btn primary" id="generateBtn" disabled>✧ &nbsp; Generate 3D Model</button></div></section>
<section class="panel rightpanel"><div class="panelhead"><span class="paneltitle">02 &nbsp; FORM EXPLORER</span><span class="micro" id="modelLabel">AWAITING SKETCH</span></div><div class="modelarea"><canvas id="three"></canvas><div class="modelplaceholder" id="placeholder"><div class="placeholderinner"><div class="orb">◇</div><h3>Your model will emerge here</h3><p>Draw a simple object in the air, then let Gemini translate its silhouette into a collection of 3D forms.</p></div></div></div><div class="viewtools"><button class="tool" id="resetBtn">↻ &nbsp; RESET VIEW</button><button class="tool" id="clearModelBtn">× &nbsp; CLEAR MODEL</button></div><div class="modelcaption"><span id="caption">INTERACTIVE THREE.JS SCENE</span><span>DRAG TO ORBIT · SCROLL TO ZOOM</span></div></section></div>
<div class="statusbar"><i class="statusdot" id="statusDot"></i><span id="status">Waiting for drawing. Start the camera when you’re ready.</span><span class="statusright" id="statusTime">STUDIO READY</span></div><div class="footer">LOCAL CAMERA PROCESSING · GEMINI API SECURED SERVER-SIDE</div></main>
<script src="https://cdn.jsdelivr.net/npm/@mediapipe/hands@0.4.1675469240/hands.js" crossorigin="anonymous"></script><script src="https://cdn.jsdelivr.net/npm/three@0.146.0/build/three.min.js"></script><script src="https://cdn.jsdelivr.net/npm/three@0.146.0/examples/js/controls/OrbitControls.js"></script>
<script>
const video=document.getElementById('video'), draw=document.getElementById('draw'), ctx=draw.getContext('2d'), empty=document.getElementById('empty');let stream=null,hands=null,running=false,processing=false,lastPoint=null,ink=0,scene,camera,renderer,controls,modelRoot=null;
const setStatus=(s,state='')=>{document.getElementById('status').textContent=s;const d=document.getElementById('statusDot');d.className='statusdot '+state;document.getElementById('statusTime').textContent=state==='busy'?'WORKING…':state==='error'?'ATTENTION':'STUDIO READY'};
function resizeDraw(){const r=draw.getBoundingClientRect(),dpr=Math.min(devicePixelRatio||1,1.5);draw.width=Math.round(r.width*dpr);draw.height=Math.round(r.height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);ctx.lineCap='round';ctx.lineJoin='round'}
function init3D(){const c=document.getElementById('three');scene=new THREE.Scene();camera=new THREE.PerspectiveCamera(38,1,.1,100);camera.position.set(5,4,7);renderer=new THREE.WebGLRenderer({canvas:c,alpha:true,antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;controls=new THREE.OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.minDistance=3;controls.maxDistance=14;scene.add(new THREE.HemisphereLight(0xffe6bd,0x221a11,2));const key=new THREE.DirectionalLight(0xffe2ae,4);key.position.set(4,7,5);key.castShadow=true;scene.add(key);const rim=new THREE.PointLight(0xc28b47,24,16);rim.position.set(-4,2,-3);scene.add(rim);const fill=new THREE.PointLight(0xfff4dc,8,14);fill.position.set(0,-2,4);scene.add(fill);const floor=new THREE.Mesh(new THREE.CircleGeometry(5,64),new THREE.MeshStandardMaterial({color:0x211d18,roughness:.55,metalness:.32}));floor.rotation.x=-Math.PI/2;floor.position.y=-1.5;floor.receiveShadow=true;scene.add(floor);const grid=new THREE.GridHelper(12,24,0x6c5738,0x3b3328);grid.position.y=-1.48;grid.material.transparent=true;grid.material.opacity=.34;scene.add(grid);function resize(){let w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}new ResizeObserver(resize).observe(c);resize();(function animate(){requestAnimationFrame(animate);controls.update();renderer.render(scene,camera)})()}
function clearModel(){if(modelRoot){scene.remove(modelRoot);modelRoot.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){if(Array.isArray(o.material))o.material.forEach(m=>m.dispose());else o.material.dispose()}});modelRoot=null}document.getElementById('placeholder').style.display='grid';document.getElementById('modelLabel').textContent='AWAITING SKETCH';document.getElementById('caption').textContent='INTERACTIVE THREE.JS SCENE'}
function buildModel(data){clearModel();modelRoot=new THREE.Group();const mat=new THREE.MeshStandardMaterial({color:0xc5a46e,metalness:.78,roughness:.25});for(const p of data.shapes){let g;const d=p.dimensions;switch(p.type){case'box':g=new THREE.BoxGeometry(d[0],d[1],d[2]);break;case'sphere':g=new THREE.SphereGeometry(d[0],32,24);break;case'cylinder':g=new THREE.CylinderGeometry(d[0],d[1],d[2],32);break;case'cone':g=new THREE.ConeGeometry(d[0],d[1],32);break;case'torus':g=new THREE.TorusGeometry(d[0],d[1],16,48);break}const m=new THREE.Mesh(g,mat.clone());m.position.set(...p.position);m.rotation.set(...p.rotation);m.castShadow=true;m.receiveShadow=true;modelRoot.add(m)}scene.add(modelRoot);document.getElementById('placeholder').style.display='none';document.getElementById('modelLabel').textContent=data.object_name.toUpperCase().slice(0,28);document.getElementById('caption').textContent=data.description.toUpperCase().slice(0,65);document.getElementById('modelLabel').title=`${data.shapes.length} forms`}
function resizeObserverCanvas(){new ResizeObserver(resizeDraw).observe(draw)}
async function startCamera(){try{if(!window.Hands)throw new Error('MediaPipe did not load. Check your internet connection and reload.');stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:{ideal:640},height:{ideal:480},frameRate:{ideal:24,max:30}},audio:false});video.srcObject=stream;await video.play();resizeDraw();empty.style.display='none';running=true;document.getElementById('camDot').classList.add('on');document.getElementById('cameraBtn').textContent='Stop Camera';document.getElementById('livebadge').textContent='LIVE · AIR DRAW';document.getElementById('livebadge').classList.add('live');setStatus('Camera ready. Raise your index finger and trace a simple shape.');document.getElementById('generateBtn').disabled=false;hands=new Hands({locateFile:f=>`https://cdn.jsdelivr.net/npm/@mediapipe/hands@0.4.1675469240/${f}`});hands.setOptions({maxNumHands:1,modelComplexity:0,minDetectionConfidence:.55,minTrackingConfidence:.5});hands.onResults(onResults);track()}catch(e){setStatus(e.message||'Could not start camera. Check browser permissions.','error')}}
async function track(){if(!running)return;try{if(video.readyState>=2)await hands.send({image:video})}catch(e){}if(running)setTimeout(track,55)}
function onResults(res){if(!running)return;const r=draw.getBoundingClientRect(),w=r.width,h=r.height;if(draw.width===0)return;const lm=res.multiHandLandmarks&&res.multiHandLandmarks[0];if(!lm){lastPoint=null;document.getElementById('handState').textContent='HAND NOT VISIBLE';return}document.getElementById('handState').textContent='HAND TRACKING ACTIVE';// Index extended, middle/ring/pinky folded: index-tip y above PIP and other fingertips below their PIPs.
const drawing=lm[8].y<lm[6].y&&lm[12].y>lm[10].y&&lm[16].y>lm[14].y;const x=lm[8].x*w,y=lm[8].y*h;if(drawing){if(lastPoint){ctx.strokeStyle='rgba(239,207,151,.94)';ctx.shadowColor='rgba(213,169,96,.5)';ctx.shadowBlur=7;ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(lastPoint.x,lastPoint.y);ctx.lineTo(x,y);ctx.stroke();ctx.shadowBlur=0;ink++}lastPoint={x,y};}else lastPoint=null;document.getElementById('handState').textContent=drawing?'DRAWING':'HAND TRACKING ACTIVE';if(ink>12)document.getElementById('generateBtn').disabled=false}
function stopCamera(){running=false;if(stream)stream.getTracks().forEach(t=>t.stop());if(hands){hands.close();hands=null}video.srcObject=null;ctx.clearRect(0,0,draw.width,draw.height);lastPoint=null;empty.style.display='flex';document.getElementById('camDot').classList.remove('on');document.getElementById('cameraBtn').textContent='Start Camera';document.getElementById('livebadge').textContent='CAMERA OFF';document.getElementById('livebadge').classList.remove('live');document.getElementById('handState').textContent='HAND TRACKING IDLE';setStatus('Camera stopped. Your sketch remains available until the canvas is cleared.');}
document.getElementById('cameraBtn').onclick=()=>running?stopCamera():startCamera();document.getElementById('clearBtn').onclick=()=>{ctx.clearRect(0,0,draw.width,draw.height);ink=0;lastPoint=null;setStatus('Canvas cleared. Raise your index finger to begin a new sketch.');};document.getElementById('clearModelBtn').onclick=()=>{clearModel();setStatus('3D model cleared. Your drawing is ready to generate again.');};document.getElementById('resetBtn').onclick=()=>{if(controls){camera.position.set(5,4,7);controls.target.set(0,0,0);controls.update()}};
document.getElementById('generateBtn').onclick=async()=>{if(processing)return;if(ink<12){setStatus('Draw a little more before generating. Make a clear outline with your index finger.','error');return}processing=true;const b=document.getElementById('generateBtn');b.disabled=true;setStatus('Capturing sketch…','busy');try{const c=document.createElement('canvas');c.width=640;c.height=480;const cx=c.getContext('2d');cx.fillStyle='#fff';cx.fillRect(0,0,c.width,c.height);cx.drawImage(draw,0,0,draw.width,draw.height,0,0,640,480);const image=c.toDataURL('image/jpeg',.78);setStatus('Sending sketch securely to Gemini…','busy');document.getElementById('modelLabel').textContent='ANALYZING';const res=await fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({image})});let data;try{data=await res.json()}catch{throw new Error('The server returned an unreadable response. Please try again.')}if(!res.ok)throw new Error(data.error||'Generation failed.');setStatus('Constructing 3D model…','busy');buildModel(data);setStatus(`Generation completed: ${data.object_name} · ${data.shapes.length} forms.`); }catch(e){setStatus(e.message||'Could not generate the model. Please retry.','error');document.getElementById('modelLabel').textContent='GENERATION ERROR'}finally{processing=false;b.disabled=false}};
window.addEventListener('beforeunload',stopCamera);init3D();resizeObserverCanvas();
</script></body></html>'''


def validate_model(data):
    if not isinstance(data, dict):
        raise ValueError("Gemini returned an invalid model description.")
    name = str(data.get("object_name", "Untitled form"))[:60].strip() or "Untitled form"
    description = str(data.get("description", "A study assembled from primitive forms."))[:180].strip()
    shapes = data.get("shapes")
    if not isinstance(shapes, list) or not 1 <= len(shapes) <= MAX_SHAPES:
        raise ValueError("Gemini could not find a clear object. Draw a larger, simpler outline and try again.")
    clean = []
    for shape in shapes:
        if not isinstance(shape, dict) or shape.get("type") not in ALLOWED_TYPES:
            raise ValueError("Gemini returned an unsupported shape. Please try a simpler drawing.")
        values = {}
        for field, length, default in (("position", 3, [0, 0, 0]), ("dimensions", 3, [1, 1, 1]), ("rotation", 3, [0, 0, 0])):
            raw = shape.get(field, default)
            if not isinstance(raw, list) or len(raw) != length:
                raise ValueError("Gemini returned incomplete shape dimensions.")
            try:
                vals = [float(v) for v in raw]
            except (TypeError, ValueError):
                raise ValueError("Gemini returned non-numeric shape measurements.")
            if any(not (-8 <= v <= 8) for v in vals):
                raise ValueError("The generated model exceeded safe scene dimensions.")
            values[field] = vals
        values["dimensions"] = [max(.08, abs(v)) for v in values["dimensions"]]
        clean.append({"type": shape["type"], **values})
    return {"object_name": name, "description": description, "shapes": clean}


@app.get("/")
def index():
    return render_template_string(HTML)


@app.post("/api/generate")
def generate():
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return jsonify(error="Gemini API key is missing. Set GEMINI_API_KEY in Windows, then restart this app."), 503
    body = request.get_json(silent=True)
    image_data = body.get("image", "") if isinstance(body, dict) else ""
    match = re.fullmatch(r"data:image/(?:jpeg|png);base64,([A-Za-z0-9+/=]+)", image_data)
    if not match:
        return jsonify(error="No valid sketch image was received. Draw on the canvas and try again."), 400
    try:
        raw = base64.b64decode(match.group(1), validate=True)
        image = Image.open(BytesIO(raw)).convert("RGB")
        image.thumbnail((768, 768))
        optimized = BytesIO()
        image.save(optimized, format="JPEG", quality=78, optimize=True)
    except (ValueError, UnidentifiedImageError, OSError):
        return jsonify(error="The sketch image could not be read. Clear the canvas and draw again."), 400

    prompt = ("Interpret this simple air-drawn sketch as one recognizable 3D object. "
              "Describe it with 1 to 8 primitive shapes from box, sphere, cylinder, cone, torus. "
              "Use dimensions in scene units, centered around origin, with positions and Euler rotations in radians. "
              "Dimensions array means [width,height,depth] for box; [radius,ignored,ignored] for sphere; "
              "[topRadius,bottomRadius,height] for cylinder; [radius,height,ignored] for cone; "
              "[majorRadius,tubeRadius,ignored] for torus. Keep total object within about 3 units. "
              "If the sketch is unclear, infer the simplest plausible object. Return only the requested JSON schema.")
    payload = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(optimized.getvalue()).decode("ascii")}}
        ]}],
        "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA, "temperature": 0.2}
    }
    try:
        response = requests.post(GEMINI_URL, headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, json=payload, timeout=(8, 60))
    except requests.Timeout:
        return jsonify(error="Gemini took too long to respond. Please try again in a moment."), 504
    except requests.RequestException:
        return jsonify(error="Could not reach Gemini. Check your internet connection and try again."), 502
    if response.status_code == 429:
        return jsonify(error="Gemini quota or rate limit reached. Check AI Studio usage and retry later."), 429
    if response.status_code in (401, 403):
        return jsonify(error="Gemini rejected the API key. Check that it is valid and enabled for the Gemini API."), 502
    if response.status_code >= 400:
        app.logger.warning("Gemini HTTP %s: %s", response.status_code, response.text[:500])
        return jsonify(error="Gemini could not analyze this image right now. Check the selected model and API access."), 502
    try:
        result = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(result)
        return jsonify(validate_model(parsed))
    except (requests.JSONDecodeError, KeyError, IndexError, TypeError, json.JSONDecodeError, ValueError) as exc:
        app.logger.warning("Invalid Gemini response: %s", str(exc)[:240])
        message = str(exc) if isinstance(exc, ValueError) and str(exc) else "Gemini returned an unreadable result. Try a clearer sketch."
        return jsonify(error=message), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)



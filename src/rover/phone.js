"use strict";
const token = document.getElementById("token");
const status = document.getElementById("status");
let ticker = null;
let active = false;
async function api(path, body={}) {
  const response = await fetch("/api/" + path, {
    method: "POST",
    headers: {"Content-Type": "application/json", "Authorization": "Bearer " + token.value},
    body: JSON.stringify(body),
    cache: "no-store"
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "request failed");
  return result;
}
async function action(name, body={}) {
  try { const result=await api(name,body); status.textContent=result.message; }
  catch(e) {status.textContent=String(e.message || e);}
}
async function stopNow() {
  active=false;clearInterval(ticker);ticker=null;
  await action("disarm");
}
document.getElementById("stop").addEventListener("click", stopNow);
document.getElementById("arm").addEventListener("click", async () => {
  if (!confirm("Request STM32 ARM? Only after physical E-stop and wiring acceptance.")) return;
  await action("arm");
});
for (const button of document.querySelectorAll(".pad button")) {
  function press(event) {
    if (active) return;
    event.preventDefault();active=true;
    button.setPointerCapture(event.pointerId);
    const axes={forward:Number(button.dataset.f), lateral:Number(button.dataset.l), turn:Number(button.dataset.t)};
    action("drive", axes);
    ticker=setInterval(() => {if (active) action("drive",axes);}, 100);
  }
  button.addEventListener("pointerdown",press);
  button.addEventListener("pointerup",stopNow);
  button.addEventListener("pointercancel",stopNow);
  button.addEventListener("lostpointercapture",() => {if(active) stopNow();});
}
document.addEventListener("visibilitychange", () => {if (document.hidden) stopNow();});
window.addEventListener("pagehide", () => {
  active=false;clearInterval(ticker);
  fetch("/api/disarm", {
    method:"POST", headers:{"Content-Type":"application/json",
                           "Authorization":"Bearer "+token.value},
    body:"{}", keepalive:true
  }).catch(() => {}); // Best-effort; STM32 timeout is authoritative.
});

const cameraToggle = document.getElementById("camera-toggle");
const cameraStatus = document.getElementById("camera-status");
const cameraPreview = document.getElementById("camera-preview");
let cameraRun = null;
let cameraImageUrl = null;

function stopCamera(message = "") {
  if (cameraRun) cameraRun.abort();
  cameraRun = null;
  if (cameraImageUrl) URL.revokeObjectURL(cameraImageUrl);
  cameraImageUrl = null;
  cameraPreview.removeAttribute("src");
  cameraPreview.hidden = true;
  cameraToggle.textContent = "Start camera";
  cameraStatus.textContent = message;
}

async function showCamera() {
  const run = new AbortController();
  cameraRun = run;
  cameraToggle.textContent = "Stop camera";
  cameraStatus.textContent = "Connecting…";
  while (!run.signal.aborted) {
    const request = new AbortController();
    const abortRequest = () => request.abort();
    run.signal.addEventListener("abort", abortRequest, {once: true});
    const timeout = setTimeout(abortRequest, 3000);
    try {
      const response = await fetch("/api/camera.jpg", {
        headers: {"Authorization": "Bearer " + token.value},
        cache: "no-store",
        signal: request.signal
      });
      if (!response.ok) {
        throw new Error(response.status === 401 ? "Check your access token." : "Camera unavailable.");
      }
      const frame = await response.blob();
      if (run.signal.aborted) return;
      const nextUrl = URL.createObjectURL(frame);
      cameraPreview.src = nextUrl;
      cameraPreview.hidden = false;
      if (cameraImageUrl) URL.revokeObjectURL(cameraImageUrl);
      cameraImageUrl = nextUrl;
      cameraStatus.textContent = "Live";
    } catch (error) {
      if (!run.signal.aborted) {
        stopCamera(request.signal.aborted ? "Camera frame timed out." : error.message);
      }
      return;
    } finally {
      clearTimeout(timeout);
      run.signal.removeEventListener("abort", abortRequest);
    }
    await new Promise(resolve => setTimeout(resolve, 200));
  }
}

cameraToggle.addEventListener("click", () => {
  if (cameraRun) stopCamera();
  else showCamera();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stopCamera();
});
window.addEventListener("pagehide", () => stopCamera());

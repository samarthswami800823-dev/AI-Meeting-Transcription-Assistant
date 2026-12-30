
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Meeting & Transcription Platform</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://unpkg.com/peerjs@1.5.1/dist/peerjs.min.js"></script>
</head>

<body class="bg-slate-900 text-slate-100 font-sans h-screen overflow-hidden">

<div id="authScreen" class="absolute inset-0 z-50 bg-slate-900 flex items-center justify-center">
<div class="bg-white text-slate-900 p-8 rounded-xl shadow-2xl w-96 flex flex-col items-center">
<h1 class="text-2xl font-bold mb-2">Welcome Back</h1>
<p class="text-sm text-slate-500 mb-6">AI Meeting Workspace</p>
<div id="authError" class="hidden w-full bg-red-100 text-red-700 p-3 rounded mb-4"></div>
<input type="text" id="username" placeholder="Username" class="w-full border-2 rounded px-4 py-2 mb-4">
<input type="password" id="password" placeholder="Password" class="w-full border-2 rounded px-4 py-2 mb-6">
<button onclick="handleAuth('login')" class="w-full bg-blue-600 text-white py-2 rounded mb-3">Login</button>
<button onclick="handleAuth('register')" class="w-full bg-slate-200 text-slate-700 py-2 rounded">Register</button>
</div>
</div>

<div id="mainApp" class="hidden w-full h-screen flex">

<aside class="w-56 bg-slate-800 flex flex-col justify-between">
<div>
<div class="p-6 border-b border-slate-700">
<h2 class="text-xl font-bold">AI Workspace</h2>
</div>
<nav class="p-4">
<button class="bg-blue-600/20 text-blue-400 px-4 py-2 rounded">Live Workspace</button>
</nav>
</div>
<div class="p-4 border-t border-slate-700">
<p id="currentUserDisplay" class="text-sm mb-3"></p>
<button onclick="logout()" class="w-full bg-red-600 px-4 py-2 rounded">Logout</button>
</div>
</aside>

<main class="flex-1 flex flex-col min-w-0">

<header class="p-5 bg-slate-800 border-b border-slate-700 flex justify-between">
<h2 class="font-semibold">Active Meeting</h2>
<span id="statusText">Standby</span>
</header>

<div class="grid grid-cols-4 gap-2 p-4 bg-slate-800">
<div class="bg-slate-700 p-3 rounded">
<p class="text-xs">Transcription</p>
<p id="statTrans" class="text-green-400">Ready</p>
</div>
<div class="bg-slate-700 p-3 rounded">
<p class="text-xs">Active Speaker</p>
<p id="statSpeaker">None</p>
</div>
<div class="bg-slate-700 p-3 rounded">
<p class="text-xs">Call Duration</p>
<p id="statTime">00:00</p>
</div>
<div class="bg-slate-700 p-3 rounded">
<p class="text-xs">My Room ID</p>
<p id="myPeerId" class="text-blue-400 text-xs break-all">Generating...</p>
</div>
</div>

<div class="flex-1 flex overflow-hidden">

<div class="w-1/2 flex flex-col border-r border-slate-700 min-w-0">
<div id="videoGrid" class="flex-1 bg-black grid grid-cols-1 md:grid-cols-2 gap-2 p-2 overflow-y-auto">
<video id="localVideo" class="w-full h-64 object-cover rounded bg-slate-800" autoplay muted playsinline></video>
</div>

<div class="p-3 bg-slate-800 flex flex-col gap-3">
<div class="flex gap-2">
<input id="inviteLink" placeholder="Enter Peer ID" class="flex-1 bg-slate-900 rounded px-3 py-2 text-sm min-w-0">
<button onclick="joinMeeting()" class="bg-blue-600 px-3 py-2 rounded text-sm">Call Peer</button>
<button onclick="startMeeting()" class="bg-green-600 px-3 py-2 rounded text-sm">Start Cam</button>
</div>
<div class="flex flex-wrap gap-2">
<button onclick="toggleAudio()" id="btnMic" class="bg-slate-700 p-2 rounded text-xs">Mic On</button>
<button onclick="toggleVideo()" id="btnCam" class="bg-slate-700 p-2 rounded text-xs">Cam On</button>
<button onclick="startScreenShare()" class="bg-slate-700 p-2 rounded text-xs">Share Screen</button>
<button onclick="endMeeting()" class="bg-red-600 p-2 rounded text-xs">End Call</button>
</div>
</div>
</div>

<div class="w-1/2 flex flex-col bg-white text-slate-900 min-w-0">

<div class="h-1/2 flex flex-col border-b">
<div class="p-3 bg-slate-100 flex justify-between">
<h3 class="font-bold text-sm">Live Transcript</h3>
<button onclick="exportToTXT()" class="text-blue-700 text-xs">Export TXT</button>
</div>
<div id="transcriptBox" class="flex-1 overflow-y-auto p-4 space-y-3 text-sm font-mono bg-slate-50"></div>
</div>

<div class="h-1/2 flex flex-col overflow-y-auto">
<div class="p-3 bg-blue-50 font-bold text-blue-800 text-sm">AI Meeting Insights</div>
<div class="p-4 space-y-4 text-sm">
<div>
<h4 class="font-semibold border-b pb-1">Decisions Made</h4>
<ul id="aiDecisions" class="list-disc pl-5"></ul>
</div>
<div>
<h4 class="font-semibold border-b pb-1">Action Items</h4>
<ul id="aiActions" class="list-disc pl-5"></ul>
</div>
<div>
<h4 class="font-semibold border-b pb-1">Questions & Deadlines</h4>
<ul id="aiQuestions" class="list-disc pl-5"></ul>
</div>
</div>
</div>

</div>
</div>
</main>
</div>

<script>
async function hashPassword(password) {
    const data = new TextEncoder().encode(password);
    const hash = await crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(hash))
        .map(b => b.toString(16).padStart(2, '0')).join('');
}

async function handleAuth(action) {
    const user = document.getElementById('username').value.trim();
    const pass = document.getElementById('password').value.trim();
    const err = document.getElementById('authError');

    if (!user || !pass) {
        err.textContent = "Please fill all fields.";
        err.classList.remove('hidden');
        return;
    }

    const hashedPass = await hashPassword(pass);
    const db = JSON.parse(localStorage.getItem('ai_meeting_users') || '{}');

    if (action === 'register') {
        if (db[user]) {
            err.textContent = "Username already exists.";
            err.classList.remove('hidden');
            return;
        }
        db[user] = {password: hashedPass, history: []};
        localStorage.setItem('ai_meeting_users', JSON.stringify(db));
        alert("Registered successfully!");
    } else {
        if (!db[user] || db[user].password !== hashedPass) {
            err.textContent = "Invalid credentials.";
            err.classList.remove('hidden');
            return;
        }
    }

    sessionStorage.setItem('activeUser', user);
    document.getElementById('authScreen').classList.add('hidden');
    document.getElementById('mainApp').classList.remove('hidden');
    document.getElementById('currentUserDisplay').textContent = "Logged in as: " + user;
    initPeerJS();
}

function logout() {
    sessionStorage.removeItem('activeUser');
    location.reload();
}

let peer = null;
let localStream = null;
let currentCall = null;
let recognition = null;
let isRecording = false;
let micOn = true;
let camOn = true;
let timerInterval;
let seconds = 0;

function initPeerJS() {
    peer = new Peer();

    peer.on('open', id => {
        document.getElementById('myPeerId').textContent = id;
    });

    peer.on('call', call => {
        if (!localStream) {
            alert("Start your camera before answering a call.");
            return;
        }
        call.answer(localStream);
        setupCallEvents(call);
    });

    peer.on('error', err => {
        console.error("PeerJS error:", err);
        alert("Peer connection error: " + err.type);
    });
}

async function startMeeting() {
    try {
        localStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        document.getElementById('localVideo').srcObject = localStream;

        const localAudioTracks = localStream.getAudioTracks();
        console.log("Local microphone tracks:", localAudioTracks.length);
        localAudioTracks.forEach(track => {
            track.enabled = true;
            console.log("Microphone track status:", track.readyState, "enabled:", track.enabled);
        });

        updateStatus("Room Active", true);
        startAI_Transcription();
        startTimer();

    } catch (err) {
        alert("Camera/Microphone access required. Please allow permissions.");
        console.error(err);
    }
}

function joinMeeting() {
    const peerId = document.getElementById('inviteLink').value.trim();

    if (!peerId || !localStream) {
        alert("Start your camera first and enter a Peer ID.");
        return;
    }

    const call = peer.call(peerId, localStream);
    setupCallEvents(call);
}

function setupCallEvents(call) {
    currentCall = call;

    call.on('stream', remoteStream => {
        let videoEl = document.getElementById(call.peer);

        if (!videoEl) {
            videoEl = document.createElement('video');
            videoEl.id = call.peer;
            videoEl.autoplay = true;
            videoEl.playsInline = true;
            videoEl.controls = true;
            videoEl.muted = false; // Remote audio must NOT be muted
            videoEl.volume = 1;
            videoEl.className = "w-full h-64 object-cover rounded bg-slate-800";
            document.getElementById('videoGrid').appendChild(videoEl);
        }

        videoEl.srcObject = remoteStream;

        // Ensure incoming audio/video tracks are enabled and try to start playback.
        remoteStream.getTracks().forEach(track => {
            track.enabled = true;
        });

        const audioTracks = remoteStream.getAudioTracks();
        if (audioTracks.length === 0) {
            console.warn("Remote stream has no audio track.");
        } else {
            console.log("Remote audio track received:", audioTracks.length);
        }

        videoEl.play().catch(error => {
            console.warn("Remote playback was blocked. Click the remote video to play audio.", error);
            videoEl.onclick = () => videoEl.play().catch(console.error);
        });
    });

    call.on('close', () => {
        const video = document.getElementById(call.peer);
        if (video) video.remove();
    });

    call.on('error', err => console.error(err));
}

async function startScreenShare() {
    try {
        const screenStream = await navigator.mediaDevices.getDisplayMedia({
            video: true
        });

        document.getElementById('localVideo').srcObject = screenStream;

        if (currentCall) {
            const sender = currentCall.peerConnection.getSenders()
                .find(s => s.track && s.track.kind === 'video');

            if (sender) sender.replaceTrack(screenStream.getVideoTracks()[0]);
        }

        screenStream.getVideoTracks()[0].onended = () => {
            document.getElementById('localVideo').srcObject = localStream;

            if (currentCall && localStream) {
                const sender = currentCall.peerConnection.getSenders()
                    .find(s => s.track && s.track.kind === 'video');

                if (sender) sender.replaceTrack(localStream.getVideoTracks()[0]);
            }
        };

    } catch (e) {
        console.log("Screen share cancelled.");
    }
}

function toggleAudio() {
    if (!localStream) {
        alert("Start camera first.");
        return;
    }

    micOn = !micOn;
    localStream.getAudioTracks().forEach(track => track.enabled = micOn);
    document.getElementById('btnMic').textContent = micOn ? "Mic On" : "Mic Off";
}

function toggleVideo() {
    if (!localStream) {
        alert("Start camera first.");
        return;
    }

    camOn = !camOn;
    localStream.getVideoTracks().forEach(track => track.enabled = camOn);
    document.getElementById('btnCam').textContent = camOn ? "Cam On" : "Cam Off";
}

function endMeeting() {
    if (currentCall) currentCall.close();

    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
    }

    isRecording = false;
    if (recognition) recognition.stop();
    clearInterval(timerInterval);
    location.reload();
}

function startAI_Transcription() {
    const SpeechRecognition = window.SpeechRecognition ||
                             window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Speech Recognition not supported. Use Chrome or Edge.");
        return;
    }

    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = event => {
        for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) {
                const text = event.results[i][0].transcript;
                const user = sessionStorage.getItem('activeUser') || 'You';

                appendTranscript(user, text);
                document.getElementById('statSpeaker').textContent = user;
                document.getElementById('statTrans').textContent = "Active";
                processAIInsights(text);
            }
        }
    };

    recognition.onerror = event => {
        console.error("Speech recognition error:", event.error);
    };

    recognition.onend = () => {
        if (isRecording) {
            try { recognition.start(); } catch (e) {}
        }
    };

    isRecording = true;
    recognition.start();
}

function appendTranscript(speaker, text) {
    const box = document.getElementById('transcriptBox');
    const p = document.createElement('p');

    const strong = document.createElement('strong');
    strong.className = "text-blue-600";
    strong.textContent = "[" + speaker + "] ";

    p.appendChild(strong);
    p.appendChild(document.createTextNode(text));
    box.appendChild(p);
    box.scrollTop = box.scrollHeight;
}

function processAIInsights(text) {
    const lower = text.toLowerCase();

    const isDecision = /(decided|agree|approved|confirmed|finalized)/i.test(lower);
    const isAction = /(need to|should|will|task|action item|assign)/i.test(lower);
    const isQuestion = text.includes('?') ||
        /(tomorrow|deadline|friday|monday|by next)/i.test(lower);

    if (isDecision) addToSummary('aiDecisions', text, 'bg-green-100');
    if (isAction) addToSummary('aiActions', text, 'bg-orange-100');
    if (isQuestion) addToSummary('aiQuestions', text, 'bg-red-100');
}

function addToSummary(listId, text, highlightClass) {
    const list = document.getElementById(listId);
    const li = document.createElement('li');
    const span = document.createElement('span');

    span.className = highlightClass + " px-1 rounded";
    span.textContent = text;

    li.appendChild(span);
    list.appendChild(li);
}

function startTimer() {
    if (timerInterval) return;

    timerInterval = setInterval(() => {
        seconds++;

        const m = String(Math.floor(seconds / 60)).padStart(2, '0');
        const s = String(seconds % 60).padStart(2, '0');

        document.getElementById('statTime').textContent = m + ":" + s;
    }, 1000);
}

function updateStatus(text, recording) {
    document.getElementById('statusText').textContent = text;
}

function exportToTXT() {
    let output = "=== AI MEETING PLATFORM EXPORT ===\n\n";
    output += "--- FULL TRANSCRIPT ---\n";

    document.querySelectorAll('#transcriptBox p').forEach(p => {
        output += p.innerText + "\n";
    });

    output += "\n--- DECISIONS ---\n";
    document.querySelectorAll('#aiDecisions li').forEach(li => {
        output += "- " + li.innerText + "\n";
    });

    output += "\n--- ACTION ITEMS ---\n";
    document.querySelectorAll('#aiActions li').forEach(li => {
        output += "- " + li.innerText + "\n";
    });

    output += "\n--- QUESTIONS & DEADLINES ---\n";
    document.querySelectorAll('#aiQuestions li').forEach(li => {
        output += "- " + li.innerText + "\n";
    });

    const blob = new Blob([output], {type: "text/plain"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "Meeting_Export_" + Date.now() + ".txt";
    a.click();
}

window.onload = function() {
    const user = sessionStorage.getItem('activeUser');

    if (user) {
        document.getElementById('authScreen').classList.add('hidden');
        document.getElementById('mainApp').classList.remove('hidden');
        document.getElementById('currentUserDisplay').textContent = "Logged in as: " + user;
        initPeerJS();
    }
};
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

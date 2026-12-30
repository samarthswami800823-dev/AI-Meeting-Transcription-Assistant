<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Meeting & Transcription Platform</title>
    <!-- Tailwind CSS for styling -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- PeerJS for WebRTC P2P -->
    <script src="https://unpkg.com/peerjs@1.5.1/dist/peerjs.min.js"></script>
</head>
<body class="bg-slate-900 text-slate-100 font-sans h-screen overflow-hidden flex selection:bg-blue-500 selection:text-white">

    <!-- ========================================== -->
    <!-- 1. AUTHENTICATION SCREEN                   -->
    <!-- ========================================== -->
    <div id="authScreen" class="absolute inset-0 z-50 bg-slate-900 flex items-center justify-center">
        <div class="bg-white text-slate-900 p-8 rounded-xl shadow-2xl w-96 flex flex-col items-center">
            <h1 class="text-2xl font-bold mb-2 text-slate-800">Welcome Back</h1>
            <p class="text-sm text-slate-500 mb-6">Sign in to your local workspace</p>
            
            <div id="authError" class="hidden w-full bg-red-100 text-red-700 text-sm p-3 rounded mb-4"></div>

            <input type="text" id="username" placeholder="Username" class="w-full border-2 border-slate-200 rounded px-4 py-2 mb-4 focus:outline-none focus:border-blue-500 transition">
            <input type="password" id="password" placeholder="Password" class="w-full border-2 border-slate-200 rounded px-4 py-2 mb-6 focus:outline-none focus:border-blue-500 transition">
            
            <button onclick="handleAuth('login')" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 rounded transition mb-3">Login</button>
            <button onclick="handleAuth('register')" class="w-full bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold py-2 rounded transition">Register</button>
        </div>
    </div>

    <!-- ========================================== -->
    <!-- 2. MAIN DASHBOARD                          -->
    <!-- ========================================== -->
    <div id="mainApp" class="hidden w-full h-full flex">
        
        <!-- Sidebar Navigation -->
        <aside class="w-64 bg-slate-800 border-r border-slate-700 flex flex-col justify-between">
            <div>
                <div class="p-6 border-b border-slate-700">
                    <h2 class="text-xl font-bold text-white flex items-center gap-2">
                        <span class="bg-blue-500 w-3 h-3 rounded-full"></span> AI Workspace
                    </h2>
                </div>
                <nav class="p-4 flex flex-col gap-2">
                    <button class="bg-blue-600/20 text-blue-400 font-medium px-4 py-2 rounded text-left">Live Workspace</button>
                    <button class="hover:bg-slate-700 text-slate-300 font-medium px-4 py-2 rounded text-left transition">Meeting History</button>
                </nav>
            </div>
            <div class="p-4 border-t border-slate-700">
                <p id="currentUserDisplay" class="text-sm text-slate-400 mb-3">Logged in as: ...</p>
                <button onclick="logout()" class="w-full bg-slate-700 hover:bg-red-600 text-white px-4 py-2 rounded transition text-sm">Secure Logout</button>
            </div>
        </aside>

        <!-- Main Content Area -->
        <main class="flex-1 flex flex-col bg-slate-900">
            
            <!-- Header & Stats -->
            <header class="h-20 border-b border-slate-700 flex items-center justify-between px-6 bg-slate-800">
                <h2 class="text-lg font-semibold">Active Session</h2>
                <div class="flex items-center gap-4">
                    <div id="statusPill" class="flex items-center gap-2 bg-slate-700 px-3 py-1 rounded-full text-sm font-medium">
                        <span id="recordingDot" class="w-2 h-2 rounded-full bg-slate-400"></span>
                        <span id="statusText">Standby</span>
                    </div>
                </div>
            </header>

            <div class="grid grid-cols-4 gap-4 p-6 bg-slate-800 border-b border-slate-700">
                <div class="bg-slate-700 p-4 rounded-lg"><p class="text-xs text-slate-400">Transcription</p><p id="statTrans" class="text-lg font-bold text-green-400">Ready</p></div>
                <div class="bg-slate-700 p-4 rounded-lg"><p class="text-xs text-slate-400">Active Speaker</p><p id="statSpeaker" class="text-lg font-bold">None</p></div>
                <div class="bg-slate-700 p-4 rounded-lg"><p class="text-xs text-slate-400">Call Duration</p><p id="statTime" class="text-lg font-bold">00:00</p></div>
                <div class="bg-slate-700 p-4 rounded-lg"><p class="text-xs text-slate-400">My Room ID</p><p id="myPeerId" class="text-sm font-mono text-blue-400 mt-1">Generating...</p></div>
            </div>

            <!-- Workspace Panels -->
            <div class="flex-1 flex overflow-hidden">
                
                <!-- Left: Media & Chat -->
                <div class="w-1/2 flex flex-col border-r border-slate-700 relative">
                    <!-- Video Grid -->
                    <div id="videoGrid" class="flex-1 bg-black grid grid-cols-1 md:grid-cols-2 gap-2 p-2 overflow-y-auto">
                        <!-- Local Video -->
                        <video id="localVideo" class="w-full h-full object-cover rounded bg-slate-800" autoplay muted playsinline></video>
                    </div>

                    <!-- Meeting Overlays/Controls -->
                    <div class="p-4 bg-slate-800 border-t border-slate-700 flex flex-col gap-3">
                        <div class="flex gap-2">
                            <input type="text" id="inviteLink" placeholder="Enter Peer ID to Join..." class="flex-1 bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-sm focus:outline-none focus:border-blue-500">
                            <button onclick="joinMeeting()" class="bg-blue-600 hover:bg-blue-500 px-4 py-1.5 rounded text-sm font-semibold transition">Call Peer</button>
                            <button onclick="startMeeting()" class="bg-emerald-600 hover:bg-emerald-500 px-4 py-1.5 rounded text-sm font-semibold transition">Start Cam</button>
                        </div>
                        <div class="flex justify-between items-center">
                            <div class="flex gap-2">
                                <button onclick="toggleAudio()" id="btnMic" class="bg-slate-700 hover:bg-slate-600 p-2 rounded text-xs">🎙️ Mic On</button>
                                <button onclick="toggleVideo()" id="btnCam" class="bg-slate-700 hover:bg-slate-600 p-2 rounded text-xs">📷 Cam On</button>
                                <button onclick="startScreenShare()" class="bg-slate-700 hover:bg-slate-600 p-2 rounded text-xs">💻 Share Screen</button>
                            </div>
                            <button onclick="endMeeting()" class="bg-red-600 hover:bg-red-500 px-4 py-1.5 rounded text-sm font-semibold transition">End Call</button>
                        </div>
                    </div>
                </div>

                <!-- Right: Smart Transcription & AI -->
                <div class="w-1/2 flex flex-col bg-white text-slate-900">
                    
                    <!-- Live Transcript -->
                    <div class="h-1/2 flex flex-col border-b border-slate-200">
                        <div class="p-3 bg-slate-100 border-b border-slate-200 flex justify-between items-center">
                            <h3 class="font-bold text-slate-700 text-sm">Live Unified Transcript</h3>
                            <button onclick="exportToTXT()" class="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded hover:bg-blue-200">Export TXT</button>
                        </div>
                        <div id="transcriptBox" class="flex-1 overflow-y-auto p-4 space-y-3 text-sm font-mono text-slate-700 bg-slate-50">
                            <!-- Transcripts appear here -->
                        </div>
                    </div>

                    <!-- AI Structured Summary -->
                    <div class="h-1/2 flex flex-col">
                        <div class="p-3 bg-blue-50 border-b border-blue-100">
                            <h3 class="font-bold text-blue-800 text-sm flex items-center gap-2">✨ Structured AI Insights</h3>
                        </div>
                        <div class="flex-1 overflow-y-auto p-4 space-y-4 text-sm bg-white">
                            <div>
                                <h4 class="font-semibold text-slate-800 border-b pb-1 mb-2">📌 Decisions Made</h4>
                                <ul id="aiDecisions" class="list-disc pl-5 text-slate-600 space-y-1"></ul>
                            </div>
                            <div>
                                <h4 class="font-semibold text-slate-800 border-b pb-1 mb-2">✅ Action Items</h4>
                                <ul id="aiActions" class="list-disc pl-5 text-slate-600 space-y-1"></ul>
                            </div>
                            <div>
                                <h4 class="font-semibold text-slate-800 border-b pb-1 mb-2">❓ Questions & Deadlines</h4>
                                <ul id="aiQuestions" class="list-disc pl-5 text-slate-600 space-y-1"></ul>
                            </div>
                        </div>
                    </div>

                </div>
            </div>
        </main>
    </div>

    <!-- Application Logic -->
    <script>
        // ==========================================
        // 1. CRYPTO & AUTHENTICATION (Locally Isolated)
        // ==========================================
        async function hashPassword(password) {
            const encoder = new TextEncoder();
            const data = encoder.encode(password);
            const hash = await crypto.subtle.digest('SHA-256', data);
            return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('');
        }

        async function handleAuth(action) {
            const user = document.getElementById('username').value.trim();
            const pass = document.getElementById('password').value.trim();
            const err = document.getElementById('authError');

            if (!user || !pass) { err.textContent = "Please fill all fields."; err.classList.remove('hidden'); return; }

            const hashedPass = await hashPassword(pass);
            const db = JSON.parse(localStorage.getItem('ai_meeting_users')) || {};

            if (action === 'register') {
                if (db[user]) { err.textContent = "Username already exists."; err.classList.remove('hidden'); return; }
                db[user] = { password: hashedPass, history: [] };
                localStorage.setItem('ai_meeting_users', JSON.stringify(db));
                alert("Registered successfully! Logging in...");
            } else if (action === 'login') {
                if (!db[user] || db[user].password !== hashedPass) {
                    err.textContent = "Invalid credentials."; err.classList.remove('hidden'); return;
                }
            }
            
            // Login Success
            sessionStorage.setItem('activeUser', user);
            document.getElementById('authScreen').classList.add('hidden');
            document.getElementById('mainApp').classList.remove('hidden');
            document.getElementById('currentUserDisplay').textContent = `Logged in as: ${user}`;
            initPeerJS();
        }

        function logout() {
            sessionStorage.removeItem('activeUser');
            location.reload();
        }

        // ==========================================
        // 2. PEER-TO-PEER WEBRTC LOGIC (Mesh Topology)
        // ==========================================
        let peer = null;
        let localStream = null;
        let currentCall = null;

        function initPeerJS() {
            peer = new Peer(); // Generates random ID using free cloud server
            peer.on('open', id => {
                document.getElementById('myPeerId').textContent = id;
            });
            peer.on('call', call => {
                // Answer incoming call automatically if we have a stream
                if (!localStream) { alert("Incoming call. Start your camera first!"); return; }
                call.answer(localStream);
                setupCallEvents(call);
            });
        }

        async function startMeeting() {
            try {
                localStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
                document.getElementById('localVideo').srcObject = localStream;
                updateStatus("Room Active", true);
                startAI_Transcription();
                startTimer();
            } catch (err) { alert("Camera/Microphone access required."); }
        }

        function joinMeeting() {
            const peerId = document.getElementById('inviteLink').value.trim();
            if (!peerId || !localStream) { alert("Start your camera first and enter a Peer ID."); return; }
            const call = peer.call(peerId, localStream);
            setupCallEvents(call);
        }

        function setupCallEvents(call) {
            currentCall = call;
            call.on('stream', remoteStream => {
                // Add new remote video
                if (!document.getElementById(call.peer)) {
                    const videoEl = document.createElement('video');
                    videoEl.id = call.peer;
                    videoEl.srcObject = remoteStream;
                    videoEl.autoplay = true;
                    videoEl.className = "w-full h-full object-cover rounded bg-slate-800 border-2 border-blue-500";
                    document.getElementById('videoGrid').appendChild(videoEl);
                }
            });
        }

        async function startScreenShare() {
            try {
                const screenStream = await navigator.mediaDevices.getDisplayMedia({ video: true });
                document.getElementById('localVideo').srcObject = screenStream;
                if(currentCall) {
                    const sender = currentCall.peerConnection.getSenders().find(s => s.track.kind === 'video');
                    sender.replaceTrack(screenStream.getVideoTracks()[0]);
                }
                screenStream.getVideoTracks()[0].onended = () => {
                    // Revert to camera
                    document.getElementById('localVideo').srcObject = localStream;
                    if(currentCall) {
                        const sender = currentCall.peerConnection.getSenders().find(s => s.track.kind === 'video');
                        sender.replaceTrack(localStream.getVideoTracks()[0]);
                    }
                };
            } catch (e) { console.log("Screen share cancelled."); }
        }

        let micOn = true; let camOn = true;
        function toggleAudio() { 
            micOn = !micOn; 
            localStream.getAudioTracks()[0].enabled = micOn; 
            document.getElementById('btnMic').textContent = micOn ? "🎙️ Mic On" : "🔇 Mic Off"; 
        }
        function toggleVideo() { 
            camOn = !camOn; 
            localStream.getVideoTracks()[0].enabled = camOn; 
            document.getElementById('btnCam').textContent = camOn ? "📷 Cam On" : "🚫 Cam Off"; 
        }
        
        function endMeeting() {
            if (currentCall) currentCall.close();
            if (localStream) localStream.getTracks().forEach(track => track.stop());
            if (recognition) recognition.stop();
            location.reload();
        }

        // ==========================================
        // 3. SMART TRANSCRIPTION (Web Speech API)
        // ==========================================
        let recognition;
        let isRecording = false;

        function startAI_Transcription() {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) { alert("Your browser does not support Speech Recognition (Use Chrome/Edge)."); return; }
            
            recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = false; // Process only finalized sentences for AI

            recognition.onresult = (event) => {
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    if (event.results[i].isFinal) {
                        const text = event.results[i][0].transcript;
                        const user = sessionStorage.getItem('activeUser') || 'You';
                        
                        // 1. Add to Transcript UI
                        appendTranscript(user, text);
                        document.getElementById('statSpeaker').textContent = user;
                        
                        // 2. Feed into AI Engine
                        processAIInsights(text);
                    }
                }
            };

            // Auto-Restart Loop Logic
            recognition.onend = () => { if (isRecording) recognition.start(); };
            
            isRecording = true;
            recognition.start();
        }

        function appendTranscript(speaker, text) {
            const box = document.getElementById('transcriptBox');
            const p = document.createElement('p');
            p.innerHTML = `<strong class="text-blue-600">[${speaker}]</strong>: ${text}`;
            box.appendChild(p);
            box.scrollTop = box.scrollHeight;
        }

        // ==========================================
        // 4. RULE-BASED AI ENGINE (Regex Parsing)
        // ==========================================
        function processAIInsights(text) {
            const lower = text.toLowerCase();
            
            // Regex Triggers
            const isDecision = /(decided|agree|approved|confirmed|finalized)/i.test(lower);
            const isAction = /(need to|should|will|task|action item|assign)/i.test(lower);
            const isQuestion = text.includes('?') || /(tomorrow|deadline|friday|monday|by next)/i.test(lower);

            if (isDecision) addToSummary('aiDecisions', text, 'bg-green-100');
            if (isAction) addToSummary('aiActions', text, 'bg-orange-100');
            if (isQuestion) addToSummary('aiQuestions', text, 'bg-red-100');
        }

        function addToSummary(listId, text, highlightClass) {
            const list = document.getElementById(listId);
            const li = document.createElement('li');
            li.innerHTML = `<span class="${highlightClass} px-1 rounded">${text}</span>`;
            list.appendChild(li);
        }

        // ==========================================
        // 5. UTILS (Timer, UI, Export)
        // ==========================================
        let timerInterval; let seconds = 0;
        function startTimer() {
            timerInterval = setInterval(() => {
                seconds++;
                const m = String(Math.floor(seconds / 60)).padStart(2, '0');
                const s = String(seconds % 60).padStart(2, '0');
                document.getElementById('statTime').textContent = `${m}:${s}`;
            }, 1000);
        }

        function updateStatus(text, recording) {
            document.getElementById('statusText').textContent = text;
            const dot = document.getElementById('recordingDot');
            if(recording) {
                dot.classList.remove('bg-slate-400');
                dot.classList.add('bg-red-500', 'animate-pulse');
            }
        }

        function exportToTXT() {
            let output = "=== AI MEETING PLATFORM EXPORT ===\n\n";
            output += "--- FULL TRANSCRIPT ---\n";
            document.querySelectorAll('#transcriptBox p').forEach(p => output += p.innerText + "\n");
            
            output += "\n--- AI INSIGHTS: DECISIONS ---\n";
            document.querySelectorAll('#aiDecisions li').forEach(li => output += "- " + li.innerText + "\n");
            
            output += "\n--- AI INSIGHTS: ACTIONS ---\n";
            document.querySelectorAll('#aiActions li').forEach(li => output += "- " + li.innerText + "\n");
            
            output += "\n--- AI INSIGHTS: QUESTIONS & DEADLINES ---\n";
            document.querySelectorAll('#aiQuestions li').forEach(li => output += "- " + li.innerText + "\n");

            const blob = new Blob([output], { type: "text/plain" });
            const a = document.createElement("a");
            a.href = URL.createObjectURL(blob);
            a.download = `Meeting_Export_${new Date().getTime()}.txt`;
            a.click();
        }
    </script>
</body>
</html>

import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
DB_PATH = os.environ.get("DATABASE_PATH", "meeting_users.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            registered_at TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            room_id TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            duration_seconds INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )''')
        conn.execute("""CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            fullname TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS transcript_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            fullname TEXT NOT NULL,
            transcript TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_room_id ON chat_messages(room_id, id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_transcript_room_id ON transcript_entries(room_id, id)")
        conn.execute("""CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, phone),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS scheduled_invites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            meeting_nickname TEXT NOT NULL,
            room_id TEXT NOT NULL,
            phone_numbers TEXT NOT NULL,
            scheduled_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")
        meeting_columns = [row[1] for row in conn.execute("PRAGMA table_info(meetings)").fetchall()]
        if "nickname" not in meeting_columns:
            conn.execute("ALTER TABLE meetings ADD COLUMN nickname TEXT NOT NULL DEFAULT ''")
        admin_name = os.environ.get("ADMIN_USERNAME", "admin")
        admin_email = os.environ.get("ADMIN_EMAIL", "admin@meeting.local")
        admin_password = os.environ.get("ADMIN_PASSWORD", "Admin@123")
        existing = conn.execute("SELECT id FROM users WHERE username=?", (admin_name,)).fetchone()
        if not existing:
            conn.execute("INSERT INTO users(fullname,username,email,password_hash,registered_at,is_admin) VALUES(?,?,?,?,?,1)",
                         ("Administrator", admin_name, admin_email, generate_password_hash(admin_password),
                          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

init_db()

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

<body class="bg-slate-900 text-slate-100 font-sans min-h-screen overflow-auto">

<div id="authScreen" class="absolute inset-0 z-50 bg-gradient-to-br from-slate-950 via-slate-900 to-blue-950 flex items-center justify-center p-4">
<div class="bg-white text-slate-900 p-8 rounded-2xl shadow-2xl w-full max-w-md">
<div class="text-center mb-6">
<div class="text-4xl mb-2">🎙️</div><h1 id="authTitle" class="text-3xl font-bold">Welcome Back</h1>
<p class="text-sm text-slate-500 mt-2">AI Meeting Assistant Workspace</p>
</div>
<div id="authError" class="hidden w-full bg-red-100 text-red-700 p-3 rounded-lg mb-4"></div>
<div id="registerFields" class="hidden">
<input type="text" id="fullname" placeholder="Full Name" class="w-full border rounded-lg px-4 py-3 mb-3">
<input type="email" id="email" placeholder="Email Address" class="w-full border rounded-lg px-4 py-3 mb-3">
</div>
<input type="text" id="username" placeholder="Username" autocomplete="username" class="w-full border rounded-lg px-4 py-3 mb-3">
<input type="password" id="password" placeholder="Password (min. 8 characters)" autocomplete="current-password" class="w-full border rounded-lg px-4 py-3 mb-4">
<button id="authSubmit" onclick="handleAuth()" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg mb-3">Login</button>
<p class="text-center text-sm text-slate-600"><span id="authSwitchText">New here?</span>
<button onclick="toggleAuthMode()" id="authSwitch" class="text-blue-700 font-semibold ml-1">Create account</button></p>
</div>
</div>

<div id="mainApp" class="hidden w-full min-h-screen">
<div id="dashboardPanel" class="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-blue-950 p-5 md:p-8">
  <div class="max-w-7xl mx-auto">
    <header class="flex flex-wrap items-center justify-between gap-4 mb-8">
      <div><p class="text-blue-300 text-sm font-semibold">AI MEETING ASSISTANT</p><h1 class="text-3xl md:text-4xl font-bold mt-1">Dashboard</h1><p class="text-slate-400 mt-2">Welcome, <span id="dashWelcome" class="text-white font-semibold"></span></p></div>
      <div class="flex gap-2"><button onclick="dashboardStartMeeting()" class="bg-blue-600 hover:bg-blue-700 px-5 py-3 rounded-xl font-semibold">＋ Start Meeting</button><button onclick="logout()" class="bg-red-600 hover:bg-red-700 px-4 py-3 rounded-xl">Logout</button></div>
    </header>
    <div class="grid md:grid-cols-3 gap-4 mb-6">
      <div class="bg-slate-800/90 border border-slate-700 rounded-2xl p-5"><p class="text-slate-400 text-sm">My Room ID</p><p id="dashRoomId" class="text-blue-300 font-mono break-all mt-2">Connecting…</p><button onclick="copyRoomId()" class="mt-3 text-sm bg-slate-700 px-3 py-2 rounded-lg">Copy Room ID</button></div>
      <div class="bg-slate-800/90 border border-slate-700 rounded-2xl p-5"><p class="text-slate-400 text-sm">My Meetings</p><p id="meetingCount" class="text-3xl font-bold mt-2">0</p><p class="text-slate-400 text-xs mt-1">Saved meeting sessions</p></div>
      <div class="bg-slate-800/90 border border-slate-700 rounded-2xl p-5"><p class="text-slate-400 text-sm">Quick Start</p><p class="font-semibold mt-2">Camera + Microphone</p><button onclick="dashboardStartMeeting()" class="mt-3 bg-green-600 px-4 py-2 rounded-lg text-sm">Open Meeting Workspace</button></div>
    </div>
    <section class="bg-slate-800/90 border border-slate-700 rounded-2xl p-5 mb-6">
      <div class="flex flex-wrap items-center justify-between gap-3 mb-4"><h2 class="text-xl font-bold">Contacts & Invitations</h2><span class="text-xs text-slate-400">Save contacts and invite through WhatsApp</span></div>
      <div class="grid md:grid-cols-2 gap-4">
        <div>
          <label class="block text-sm text-slate-300 mb-1">Search Contact</label>
          <input id="contactSearch" onfocus="showContactResults()" oninput="renderContactResults()" placeholder="Click or type name / mobile number" class="w-full rounded-xl bg-slate-900 border border-slate-600 px-4 py-3 text-white">
          <div id="contactResults" class="hidden mt-2 max-h-48 overflow-y-auto rounded-xl border border-slate-600 bg-slate-900 p-2"></div>
          <div class="grid grid-cols-2 gap-2 mt-3"><input id="newContactName" placeholder="Contact name" class="min-w-0 rounded-lg bg-slate-900 border border-slate-600 px-3 py-2"><input id="newContactPhone" placeholder="Mobile number" inputmode="tel" class="min-w-0 rounded-lg bg-slate-900 border border-slate-600 px-3 py-2"></div>
          <button onclick="saveContact()" class="mt-2 bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-lg text-sm font-semibold">＋ Save Contact</button>
          <div id="contactStatus" class="text-xs text-slate-400 mt-2"></div>
        </div>
        <div>
          <label class="block text-sm text-slate-300 mb-1">Meeting Nickname</label>
          <input id="meetingNickname" maxlength="80" placeholder="e.g. Project Meeting / Online Class" class="w-full rounded-xl bg-slate-900 border border-slate-600 px-4 py-3">
          <p class="text-xs text-slate-400 mt-2">हे नाव Meeting History मध्ये दिसेल.</p>
          <div class="grid grid-cols-2 gap-2 mt-4">
            <button onclick="inviteSelected('single')" class="bg-indigo-600 hover:bg-indigo-700 rounded-lg px-3 py-2 text-sm">Single Invite</button>
            <button onclick="inviteSelected('group')" class="bg-indigo-600 hover:bg-indigo-700 rounded-lg px-3 py-2 text-sm">Group Invite</button>
            <button onclick="inviteSelected('direct')" class="bg-green-600 hover:bg-green-700 rounded-lg px-3 py-2 text-sm">Direct WhatsApp</button>
            <button onclick="scheduleSelectedInvite()" class="bg-amber-600 hover:bg-amber-700 rounded-lg px-3 py-2 text-sm">Schedule Invite</button>
          </div>
          <p class="text-xs text-slate-400 mt-2">Invite करण्यासाठी Search Contact मधून एक किंवा अधिक contacts निवडा.</p>
        </div>
      </div>
    </section>
    <div class="grid lg:grid-cols-2 gap-6">
      <section class="bg-slate-800/90 border border-slate-700 rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4"><h2 class="text-xl font-bold">Meeting History</h2><button onclick="loadDashboardData()" class="text-blue-300 text-sm">Refresh</button></div>
        <div class="overflow-x-auto"><table class="w-full text-sm text-left"><thead class="text-slate-400 border-b border-slate-700"><tr><th class="py-3 pr-3">Meeting Name</th><th class="py-3 pr-3">Room ID</th><th class="py-3 pr-3">Started</th><th class="py-3">Duration</th></tr></thead><tbody id="meetingHistoryRows"><tr><td colspan="4" class="py-4 text-slate-400">No meetings yet.</td></tr></tbody></table></div>
      </section>
      <section id="dashboardUsersCard" class="hidden bg-slate-800/90 border border-slate-700 rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4"><h2 class="text-xl font-bold">Registered Users</h2><span id="dashboardUsersCount" class="text-purple-300 text-sm"></span></div>
        <div class="overflow-x-auto"><table class="w-full text-sm text-left"><thead class="text-slate-400 border-b border-slate-700"><tr><th class="py-3 pr-3">Name</th><th class="py-3 pr-3">Username</th><th class="py-3">Registered At</th></tr></thead><tbody id="dashboardUsersRows"></tbody></table></div>
        <p class="text-xs text-slate-500 mt-3">Only visible to the administrator.</p>
      </section>
    </div>
  </div>
</div>
<div id="meetingWorkspace" class="hidden w-full min-h-screen lg:h-screen flex flex-col lg:flex-row">

<aside class="w-full lg:w-56 bg-slate-800 flex flex-col justify-between">
<div>
<div class="p-6 border-b border-slate-700">
<h2 class="text-xl font-bold">AI Workspace</h2>
</div>
<nav class="p-4">
<button class="bg-blue-600/20 text-blue-400 px-4 py-2 rounded mb-3">Live Workspace</button>
<button id="usersBtn" onclick="showRegisteredUsers()" class="hidden bg-purple-600 px-4 py-2 rounded text-sm">Registered Users (Admin)</button>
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

<div class="flex-1 flex flex-col lg:flex-row overflow-auto min-h-0">

<div class="w-full lg:w-1/2 flex flex-col border-r border-slate-700 min-w-0">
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
<div class="flex flex-wrap items-center gap-2">
<label for="transcriptionLanguage" class="text-xs text-slate-300">Transcription Language</label>
<select id="transcriptionLanguage" onchange="changeTranscriptionLanguage()" class="border rounded px-2 py-2 text-xs bg-white text-slate-900">
<option value="en-US">English</option>
<option value="mr-IN">मराठी (Marathi)</option>
<option value="hi-IN">हिंदी (Hindi)</option>
</select>
<button onclick="startTranscription()" class="bg-green-600 hover:bg-green-700 text-white px-3 py-2 rounded text-xs">Start Transcription</button>
<button onclick="stopTranscription()" class="bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded text-xs">Stop Transcription</button>
<button onclick="saveTranscript()" class="bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded text-xs">Save Transcript</button>
<button onclick="shareTranscript()" class="bg-purple-600 hover:bg-purple-700 text-white px-3 py-2 rounded text-xs">Share Transcript</button>
</div>
<div id="transcriptionMessage" class="text-xs text-slate-300">Transcription stopped</div>
</div>
</div>

<div class="w-full lg:w-1/2 flex flex-col bg-white text-slate-900 min-w-0 min-h-[650px]">

<div class="h-1/2 flex flex-col border-b">
<div class="p-3 bg-slate-100 flex items-center justify-between gap-2">
<h3 class="font-bold text-sm">Live Transcript</h3>
<span class="text-xs text-slate-500">Transcript appears below</span>
</div>
<div id="transcriptBox" class="flex-1 overflow-y-auto p-4 space-y-3 text-sm font-mono bg-slate-50"></div>
</div>

<div class="h-1/2 min-h-0 flex flex-col overflow-hidden">
<div class="h-full min-h-0 flex flex-col border-t bg-white text-slate-900">
  <div class="p-3 bg-indigo-50 text-indigo-800 font-bold text-sm flex justify-between">
    <span>Meeting Chat</span><span id="chatStatus" class="text-xs font-normal">Waiting for room…</span>
  </div>
  <div id="chatMessages" class="flex-1 overflow-y-auto p-3 space-y-2 text-sm bg-white"></div>
  <div class="p-2 border-t flex gap-2">
    <input id="chatInput" type="text" maxlength="2000" placeholder="Type a message…" class="flex-1 min-w-0 border rounded-lg px-3 py-2 text-sm">
    <button onclick="sendChatMessage()" class="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm">Send</button>
  </div>
</div>
</div>

</div>
</div>
</main>
</div>
</div>

<div id="usersModal" class="hidden fixed inset-0 z-40 bg-black/70 flex items-center justify-center p-4">
 <div class="bg-white text-slate-900 rounded-xl w-full max-w-4xl max-h-[85vh] overflow-auto p-6">
  <div class="flex justify-between items-center mb-4"><h2 class="text-xl font-bold">Registered Users</h2><button onclick="closeUsers()" class="bg-red-600 text-white px-3 py-2 rounded">Close</button></div>
  <p id="usersCount" class="text-sm text-slate-600 mb-3"></p>
  <div class="overflow-x-auto"><table class="w-full text-sm text-left"><thead class="bg-slate-100"><tr><th class="p-3">#</th><th class="p-3">Full Name</th><th class="p-3">Username</th><th class="p-3">Email</th><th class="p-3">Registered At</th></tr></thead><tbody id="usersTable"></tbody></table></div>
 </div>
</div>

<script>
let authMode = "login";
function toggleAuthMode() {
    authMode = authMode === "login" ? "register" : "login";
    document.getElementById("registerFields").classList.toggle("hidden", authMode !== "register");
    document.getElementById("authTitle").textContent = authMode === "register" ? "Create Account" : "Welcome Back";
    document.getElementById("authSubmit").textContent = authMode === "register" ? "Register" : "Login";
    document.getElementById("authSwitchText").textContent = authMode === "register" ? "Already registered?" : "New here?";
    document.getElementById("authSwitch").textContent = authMode === "register" ? "Login" : "Create account";
    document.getElementById("password").placeholder = authMode === "register" ? "Password (min. 8 characters)" : "Password";
    document.getElementById("authError").classList.add("hidden");
}
async function handleAuth() {
    const err = document.getElementById("authError");
    const payload = {
        fullname: document.getElementById("fullname").value.trim(),
        email: document.getElementById("email").value.trim(),
        username: document.getElementById("username").value.trim(),
        password: document.getElementById("password").value
    };
    if (!payload.username || !payload.password || (authMode === "register" && (!payload.fullname || !payload.email))) {
        err.textContent = "Please fill all required fields."; err.classList.remove("hidden"); return;
    }
    if (authMode === "register" && payload.password.length < 8) {
        err.textContent = "Password must be at least 8 characters."; err.classList.remove("hidden"); return;
    }
    try {
        const response = await fetch("/api/auth/" + authMode, {
            method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)
        });
        const data = await response.json();
        if (!response.ok) { err.textContent = data.error || "Authentication failed."; err.classList.remove("hidden"); return; }
        enterApp(data.user);
    } catch (e) { err.textContent = "Server connection failed. Please try again."; err.classList.remove("hidden"); }
}
function enterApp(user) {
    document.getElementById("authScreen").classList.add("hidden");
    document.getElementById("mainApp").classList.remove("hidden");
    document.getElementById("dashboardPanel").classList.remove("hidden");
    document.getElementById("meetingWorkspace").classList.add("hidden");
    currentUser = user;
    sessionStorage.setItem("activeUser", user.fullname || user.username || user.email || "User");
    document.getElementById("currentUserDisplay").textContent = "Logged in as: " + (user.fullname || user.username);
    document.getElementById("dashWelcome").textContent = user.fullname || user.username;
    if (user.is_admin) {
        document.getElementById("usersBtn").classList.remove("hidden");
        document.getElementById("dashboardUsersCard").classList.remove("hidden");
    }
    initPeerJS();
    loadDashboardData(user.is_admin);
    loadContacts();
}
function dashboardStartMeeting() {
    pendingMeetingNickname = document.getElementById("meetingNickname")?.value.trim() || "";
    document.getElementById("dashboardPanel").classList.add("hidden");
    document.getElementById("meetingWorkspace").classList.remove("hidden");
    startMeeting();
}
function copyRoomId() {
    const roomId = document.getElementById("dashRoomId").textContent;
    if (!roomId || roomId === "Connecting…") return alert("Room ID is not ready yet.");
    navigator.clipboard.writeText(roomId).then(() => alert("Room ID copied!")).catch(() => alert("Copy failed. Please copy the ID manually."));
}
async function loadDashboardData(isAdmin) {
    try {
        const h = await fetch("/api/meetings/history");
        if (h.ok) {
            const data = await h.json();
            document.getElementById("meetingCount").textContent = data.meetings.length;
            const rows = document.getElementById("meetingHistoryRows");
            rows.innerHTML = "";
            if (!data.meetings.length) rows.innerHTML = '<tr><td colspan="4" class="py-4 text-slate-400">No meetings yet. Click Start Meeting.</td></tr>';
            data.meetings.forEach(m => {
                const tr = document.createElement("tr"); tr.className = "border-b border-slate-700";
                [m.nickname || "Untitled Meeting", m.room_id, m.started_at, formatDuration(m.duration_seconds)].forEach(v => {
                    const td = document.createElement("td"); td.className = "py-3 pr-3"; td.textContent = v; tr.appendChild(td);
                });
                rows.appendChild(tr);
            });
        }
        if (isAdmin) {
            const u = await fetch("/api/admin/users");
            if (u.ok) {
                const data = await u.json();
                document.getElementById("dashboardUsersCount").textContent = data.users.length + " users";
                const rows = document.getElementById("dashboardUsersRows"); rows.innerHTML = "";
                data.users.forEach(user => {
                    const tr = document.createElement("tr"); tr.className = "border-b border-slate-700";
                    [user.fullname, user.username, user.registered_at].forEach(v => {
                        const td = document.createElement("td"); td.className = "py-3 pr-3"; td.textContent = v; tr.appendChild(td);
                    });
                    rows.appendChild(tr);
                });
            }
        }
    } catch (e) { console.error("Dashboard load failed", e); }
}
async function loadContacts() {
    try { const r = await fetch("/api/contacts"); if (r.ok) { const d = await r.json(); savedContacts = d.contacts || []; renderContactResults(); } }
    catch (e) { console.error("Contacts load failed", e); }
}
function showContactResults() { document.getElementById("contactResults").classList.remove("hidden"); renderContactResults(); }
function renderContactResults() {
    const box = document.getElementById("contactResults"); if (!box) return;
    const q = (document.getElementById("contactSearch")?.value || "").trim().toLowerCase();
    const matches = savedContacts.filter(c => !q || c.name.toLowerCase().includes(q) || c.phone.includes(q));
    box.innerHTML = "";
    if (!matches.length) { box.innerHTML = '<p class="text-sm text-slate-400 p-2">No contacts found. Add a contact below.</p>'; return; }
    matches.forEach(c => {
        const row = document.createElement("label"); row.className = "flex items-center gap-3 p-2 rounded-lg hover:bg-slate-800 cursor-pointer";
        const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = selectedContactIds.has(c.id); cb.onchange = () => { cb.checked ? selectedContactIds.add(c.id) : selectedContactIds.delete(c.id); };
        const info = document.createElement("span"); info.className = "flex-1 text-sm"; info.textContent = c.name + " — " + c.phone;
        const del = document.createElement("button"); del.type = "button"; del.className = "text-red-400 text-xs"; del.textContent = "Delete"; del.onclick = (e) => { e.preventDefault(); e.stopPropagation(); deleteContact(c.id); };
        row.append(cb, info, del); box.appendChild(row);
    });
}
async function saveContact() {
    const name = document.getElementById("newContactName").value.trim();
    const phone = document.getElementById("newContactPhone").value.trim();
    const status = document.getElementById("contactStatus");
    if (!name || !phone) { status.textContent = "Name आणि mobile number भरा."; return; }
    const r = await fetch("/api/contacts", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({name, phone})});
    const d = await r.json(); status.textContent = d.error || "Contact saved.";
    if (r.ok) { document.getElementById("newContactName").value=""; document.getElementById("newContactPhone").value=""; await loadContacts(); showContactResults(); }
}
async function deleteContact(id) {
    if (!confirm("Delete this contact?")) return;
    const r = await fetch("/api/contacts/" + id, {method:"DELETE"});
    if (r.ok) { selectedContactIds.delete(id); await loadContacts(); }
}
function chosenContacts() { return savedContacts.filter(c => selectedContactIds.has(c.id)); }
function getInviteLink() {
    const room = document.getElementById("dashRoomId").textContent.trim();
    if (!room || room === "Connecting…") return "";
    return location.origin + "/?room=" + encodeURIComponent(room);
}
function inviteMessage() {
    const nickname = document.getElementById("meetingNickname").value.trim() || "Meeting";
    return "You are invited to " + nickname + ". Join using this meeting ID: " + document.getElementById("dashRoomId").textContent.trim() + "\nOpen platform: " + getInviteLink();
}
function inviteSelected(mode) {
    const contacts = chosenContacts();
    if (!contacts.length) return alert("Search Contact मधून contact निवडा.");
    if (mode === "single" && contacts.length !== 1) return alert("Single Invite साठी एकच contact निवडा.");
    const msg = encodeURIComponent(inviteMessage());
    if (mode === "group") { window.open("https://wa.me/?text=" + msg, "_blank"); alert("Group Invite: WhatsApp मध्ये group निवडा आणि message पाठवा."); return; }
    const c = contacts[0];
    const phone = c.phone.replace(/\D/g, "");
    if (!phone) return alert("Invalid mobile number.");
    window.open("https://wa.me/" + phone + "?text=" + msg, "_blank");
}
async function scheduleSelectedInvite() {
    const contacts = chosenContacts();
    if (!contacts.length) return alert("Schedule Invite साठी contacts निवडा.");
    const when = prompt("Schedule date and time (YYYY-MM-DDTHH:MM):");
    if (!when) return;
    const dt = new Date(when);
    if (Number.isNaN(dt.getTime()) || dt <= new Date()) return alert("Future date and time निवडा.");
    const r = await fetch("/api/invites/schedule", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({nickname:document.getElementById("meetingNickname").value.trim() || "Meeting", room_id:document.getElementById("dashRoomId").textContent.trim(), phones:contacts.map(c=>c.phone), scheduled_at:dt.toISOString()})});
    const d = await r.json();
    if (!r.ok) return alert(d.error || "Could not schedule invite.");
    alert("Invite reminder saved for " + dt.toLocaleString() + ". त्या वेळी WhatsApp उघडून message पाठवावा लागेल.");
}

function formatDuration(total) {
    total = Number(total || 0);
    const mins = Math.floor(total / 60), secs = total % 60;
    return mins + "m " + secs + "s";
}
async function logout() {
    await fetch("/api/auth/logout", {method: "POST"});
    location.reload();
}
async function showRegisteredUsers() {
    const response = await fetch("/api/admin/users");
    if (!response.ok) { alert("Admin access required."); return; }
    const data = await response.json();
    document.getElementById("usersCount").textContent = "Total registered accounts: " + data.users.length;
    const tbody = document.getElementById("usersTable"); tbody.innerHTML = "";
    data.users.forEach((u, i) => {
        const tr = document.createElement("tr"); tr.className = "border-b";
        [i + 1, u.fullname, u.username, u.email, u.registered_at].forEach(value => {
            const td = document.createElement("td"); td.className = "p-3"; td.textContent = value; tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });
    document.getElementById("usersModal").classList.remove("hidden");
}
function closeUsers() { document.getElementById("usersModal").classList.add("hidden"); }

let peer = null;
let localStream = null;
let currentCall = null;
let recognition = null;
let isRecording = false;
let micOn = true;
let camOn = true;
let timerInterval;
let seconds = 0;
let activeMeetingRecord = null;
let currentUser = null;
let activeRoomId = "";
let chatPollTimer = null;
let transcriptPollTimer = null;
let lastChatId = 0;
let lastTranscriptId = 0;
let transcriptSyncBusy = false;
let pendingMeetingNickname = "";
let savedContacts = [];
let selectedContactIds = new Set();

async function createMeetingHistory() {
    if (activeMeetingRecord) return;
    try {
        const response = await fetch("/api/meetings/start", {method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({nickname: pendingMeetingNickname})});
        const data = await response.json();
        if (response.ok) {
            activeMeetingRecord = data.meeting_id;
            loadDashboardData();
        }
    } catch (e) { console.error("Could not save meeting start", e); }
}

async function finishMeetingHistory() {
    if (!activeMeetingRecord) return;
    const id = activeMeetingRecord;
    activeMeetingRecord = null;
    try {
        await fetch("/api/meetings/" + id + "/end", {method: "POST"});
    } catch (e) { console.error("Could not save meeting end", e); }
}

function initPeerJS() {
    peer = new Peer();

    peer.on('open', id => {
        document.getElementById('myPeerId').textContent = id;
        document.getElementById('dashRoomId').textContent = id;
        // Host's PeerJS ID is also the shared meeting room key.
        if (!activeRoomId) activeRoomId = id;
        startRoomSync();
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
        createMeetingHistory();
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

    activeRoomId = peerId;
    lastChatId = 0;
    lastTranscriptId = 0;
    startRoomSync();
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

async function endMeeting() {
    await finishMeetingHistory();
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
    startTranscription();
}

function startTranscription() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        alert("Speech Recognition is not supported. Please use Chrome or Edge.");
        return;
    }
    if (isRecording && recognition) {
        document.getElementById("transcriptionMessage").textContent = "Transcription is already running.";
        return;
    }

    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = false;
    recognition.lang = document.getElementById("transcriptionLanguage").value || "en-US";

    recognition.onresult = event => {
        for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) {
                const transcriptText = event.results[i][0].transcript.trim();
                const user = sessionStorage.getItem("activeUser") || "You";
                if (!transcriptText) continue;
                appendTranscript(user, transcriptText);
                document.getElementById("statSpeaker").textContent = user;
                document.getElementById("statTrans").textContent = "Active";
                publishTranscript(transcriptText);
            }
        }
    };
    recognition.onerror = event => {
        console.error("Speech recognition error:", event.error);
        const messages = {
            "not-allowed": "Microphone permission denied. Allow microphone access in browser settings.",
            "service-not-allowed": "Speech recognition service is blocked. Try Chrome or Edge.",
            "audio-capture": "No microphone detected. Connect or enable a microphone.",
            "no-speech": "No speech detected. Keep speaking near the microphone.",
            "network": "Speech recognition network error. Check your internet connection."
        };
        document.getElementById("transcriptionMessage").textContent =
            messages[event.error] || ("Recognition issue: " + event.error);
        if (["not-allowed", "service-not-allowed", "audio-capture"].includes(event.error)) {
            isRecording = false;
        }
    };
    recognition.onend = () => {
        if (isRecording) {
            // Restart after normal end; fatal errors switch isRecording off above.
            setTimeout(() => {
                if (isRecording && recognition) {
                    try { recognition.start(); } catch (e) {
                        document.getElementById("transcriptionMessage").textContent =
                            "Could not restart recognition. Press Start Transcription again.";
                    }
                }
            }, 400);
        } else {
            document.getElementById("transcriptionMessage").textContent = "Transcription stopped.";
        }
    };

    isRecording = true;
    try {
        recognition.start();
        document.getElementById("transcriptionMessage").textContent =
            "Listening in " + document.getElementById("transcriptionLanguage").selectedOptions[0].text + "…";
        document.getElementById("statTrans").textContent = "Active";
    } catch (e) {
        isRecording = false;
        alert("Could not start transcription. Please try again.");
    }
}

function stopTranscription() {
    isRecording = false;
    if (recognition) {
        try { recognition.stop(); } catch (e) {}
    }
    document.getElementById("statTrans").textContent = "Stopped";
    document.getElementById("transcriptionMessage").textContent = "Transcription stopped.";
}

function changeTranscriptionLanguage() {
    const selected = document.getElementById("transcriptionLanguage").value;
    if (isRecording) {
        stopTranscription();
        startTranscription();
    }
    document.getElementById("transcriptionMessage").textContent =
        "Language selected: " + document.getElementById("transcriptionLanguage").selectedOptions[0].text;
}

function getTranscriptText() {
    const lines = Array.from(document.querySelectorAll("#transcriptBox p")).map(p => p.innerText);
    return "=== AI MEETING TRANSCRIPT ===\nLanguage: " +
        document.getElementById("transcriptionLanguage").selectedOptions[0].text +
        "\n\n" + lines.join("\n");
}

function saveTranscript() {
    const output = getTranscriptText();
    if (!document.querySelector("#transcriptBox p")) {
        alert("Transcript is empty. Start transcription and speak first.");
        return;
    }
    const blob = new Blob([output], {type: "text/plain;charset=utf-8"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "Transcript_" + Date.now() + ".txt";
    a.click();
    URL.revokeObjectURL(a.href);
}

async function shareTranscript() {
    const output = getTranscriptText();
    if (!document.querySelector("#transcriptBox p")) {
        alert("Transcript is empty. Start transcription and speak first.");
        return;
    }
    try {
        if (navigator.share) {
            await navigator.share({title: "AI Meeting Transcript", text: output});
        } else if (navigator.clipboard) {
            await navigator.clipboard.writeText(output);
            alert("Transcript copied to clipboard. You can paste and share it.");
        } else {
            alert("Sharing is not supported in this browser. Use Save to download transcript.");
        }
    } catch (e) {
        if (e.name !== "AbortError") console.error("Share failed", e);
    }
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

function startRoomSync() {
    if (!activeRoomId) return;
    const status = document.getElementById("chatStatus");
    if (status) status.textContent = "Room: " + activeRoomId;
    if (chatPollTimer) clearInterval(chatPollTimer);
    if (transcriptPollTimer) clearInterval(transcriptPollTimer);
    pollChatMessages();
    pollSharedTranscripts();
    chatPollTimer = setInterval(pollChatMessages, 1500);
    transcriptPollTimer = setInterval(pollSharedTranscripts, 1800);
}

async function sendChatMessage() {
    const input = document.getElementById("chatInput");
    const message = input.value.trim();
    if (!message) return;
    if (!activeRoomId) {
        alert("Join a meeting first. Enter the host Peer ID and click Call Peer.");
        return;
    }
    try {
        const response = await fetch("/api/chat/send", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({room_id: activeRoomId, message})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Message could not be sent.");
        input.value = "";
        pollChatMessages();
    } catch (error) {
        alert(error.message || "Chat send failed. Check your connection.");
    }
}

async function pollChatMessages() {
    if (!activeRoomId) return;
    try {
        const response = await fetch("/api/chat/messages?room_id=" +
            encodeURIComponent(activeRoomId) + "&after=" + lastChatId);
        if (!response.ok) return;
        const data = await response.json();
        const box = document.getElementById("chatMessages");
        data.messages.forEach(message => {
            lastChatId = Math.max(lastChatId, Number(message.id));
            const wrap = document.createElement("div");
            wrap.className = "rounded-lg bg-slate-100 p-2";
            const name = document.createElement("div");
            name.className = "font-semibold text-indigo-700 text-xs mb-1";
            name.textContent = message.fullname + " · " + message.created_at;
            const body = document.createElement("div");
            body.className = "break-words";
            body.textContent = message.message;
            wrap.appendChild(name); wrap.appendChild(body); box.appendChild(wrap);
        });
        if (data.messages.length) box.scrollTop = box.scrollHeight;
    } catch (error) { console.error("Chat polling failed", error); }
}

async function publishTranscript(transcriptText) {
    if (!activeRoomId || transcriptSyncBusy) return;
    transcriptSyncBusy = true;
    try {
        await fetch("/api/transcript/publish", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({room_id: activeRoomId, transcript: transcriptText})
        });
    } catch (error) {
        console.error("Transcript sync failed", error);
    } finally {
        transcriptSyncBusy = false;
    }
}

async function pollSharedTranscripts() {
    if (!activeRoomId) return;
    try {
        const response = await fetch("/api/transcript/shared?room_id=" +
            encodeURIComponent(activeRoomId) + "&after=" + lastTranscriptId);
        if (!response.ok) return;
        const data = await response.json();
        data.transcripts.forEach(item => {
            lastTranscriptId = Math.max(lastTranscriptId, Number(item.id));
            // The current browser already displayed its own recognition result.
            if (Number(item.user_id) === Number(currentUser && currentUser.id)) return;
            appendTranscript(item.fullname, item.transcript);
        });
    } catch (error) { console.error("Transcript polling failed", error); }
}

document.addEventListener("DOMContentLoaded", () => {
    const chatInput = document.getElementById("chatInput");
    if (chatInput) chatInput.addEventListener("keydown", event => {
        if (event.key === "Enter") sendChatMessage();
    });
});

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

    const blob = new Blob([output], {type: "text/plain"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "Meeting_Export_" + Date.now() + ".txt";
    a.click();
}

window.onload = async function() {
    try {
        const response = await fetch("/api/auth/me");
        const data = await response.json();
        if (data.user) enterApp(data.user);
    } catch (e) { console.log("Not logged in."); }
};
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}
    fullname = data.get("fullname", "").strip()
    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not fullname or not username or not email or not password:
        return jsonify(error="Please fill all required fields."), 400
    if len(password) < 8:
        return jsonify(error="Password must be at least 8 characters."), 400
    try:
        with get_db() as conn:
            conn.execute("INSERT INTO users(fullname,username,email,password_hash,registered_at) VALUES(?,?,?,?,?)",
                         (fullname, username, email, generate_password_hash(password),
                          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    except sqlite3.IntegrityError:
        return jsonify(error="Username or email already registered."), 409
    session["user_id"] = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()["id"]
    with get_db() as conn:
        created = conn.execute("SELECT id,fullname,username,email,is_admin FROM users WHERE username=?", (username,)).fetchone()
    return jsonify(message="Registration successful.", user=dict(created))

@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE username=? OR email=?", (username, username.lower())).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify(error="Invalid username/email or password."), 401
    session["user_id"] = user["id"]
    return jsonify(user={"id": user["id"], "fullname": user["fullname"], "username": user["username"],
                         "email": user["email"], "is_admin": bool(user["is_admin"])})

@app.get("/api/auth/me")
def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(user=None)
    with get_db() as conn:
        user = conn.execute("SELECT id,fullname,username,email,is_admin FROM users WHERE id=?", (user_id,)).fetchone()
    if not user:
        session.clear()
        return jsonify(user=None)
    return jsonify(user={"id": user["id"], "fullname": user["fullname"], "username": user["username"],
                         "email": user["email"], "is_admin": bool(user["is_admin"])})

@app.post("/api/auth/logout")
def logout():
    session.clear()
    return jsonify(message="Logged out.")

@app.post("/api/meetings/start")
def meeting_start():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    data = request.get_json(silent=True) or {}
    nickname = str(data.get("nickname", "")).strip()[:80] or "Untitled Meeting"
    room_id = "Room-" + datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + str(user_id)
    with get_db() as conn:
        cur = conn.execute("INSERT INTO meetings(user_id,room_id,started_at,nickname) VALUES(?,?,?,?)",
                           (user_id, room_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), nickname))
        meeting_id = cur.lastrowid
    return jsonify(meeting_id=meeting_id, room_id=room_id)

@app.post("/api/meetings/<int:meeting_id>/end")
def meeting_end(meeting_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    with get_db() as conn:
        row = conn.execute("SELECT id,started_at FROM meetings WHERE id=? AND user_id=?",
                           (meeting_id, user_id)).fetchone()
        if not row:
            return jsonify(error="Meeting not found."), 404
        start = datetime.strptime(row["started_at"], "%Y-%m-%d %H:%M:%S")
        duration = max(0, int((datetime.now() - start).total_seconds()))
        conn.execute("UPDATE meetings SET ended_at=?,duration_seconds=? WHERE id=?",
                     (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), duration, meeting_id))
    return jsonify(message="Meeting history saved.", duration_seconds=duration)

@app.get("/api/meetings/history")
def meeting_history():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    with get_db() as conn:
        rows = conn.execute("SELECT room_id,nickname,started_at,duration_seconds FROM meetings WHERE user_id=? ORDER BY id DESC LIMIT 50",
                            (user_id,)).fetchall()
    return jsonify(meetings=[dict(row) for row in rows])

@app.get("/api/contacts")
def contacts_list():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    with get_db() as conn:
        rows = conn.execute("SELECT id,name,phone FROM contacts WHERE user_id=? ORDER BY name COLLATE NOCASE", (user_id,)).fetchall()
    return jsonify(contacts=[dict(row) for row in rows])

@app.post("/api/contacts")
def contacts_add():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    digits = "".join(ch for ch in phone if ch.isdigit())
    if not name or len(digits) < 7 or len(digits) > 15:
        return jsonify(error="Valid name आणि mobile number द्या."), 400
    try:
        with get_db() as conn:
            cur = conn.execute("INSERT INTO contacts(user_id,name,phone,created_at) VALUES(?,?,?,?)",
                               (user_id, name, phone, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            contact_id = cur.lastrowid
    except sqlite3.IntegrityError:
        return jsonify(error="हा mobile number आधीच सेव्ह आहे."), 409
    return jsonify(id=contact_id, message="Contact saved."), 201

@app.delete("/api/contacts/<int:contact_id>")
def contacts_delete(contact_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    with get_db() as conn:
        cur = conn.execute("DELETE FROM contacts WHERE id=? AND user_id=?", (contact_id, user_id))
    if cur.rowcount == 0:
        return jsonify(error="Contact not found."), 404
    return jsonify(message="Contact deleted.")

@app.post("/api/invites/schedule")
def schedule_invite():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    data = request.get_json(silent=True) or {}
    nickname = str(data.get("nickname", "Meeting")).strip()[:80] or "Meeting"
    room_id = str(data.get("room_id", "")).strip()
    phones = data.get("phones", [])
    scheduled_at = str(data.get("scheduled_at", "")).strip()
    if not room_id or not isinstance(phones, list) or not phones or len(phones) > 100:
        return jsonify(error="Meeting and at least one contact are required."), 400
    try:
        dt = datetime.fromisoformat(scheduled_at.replace("Z", "+00:00"))
        if dt.timestamp() <= datetime.now().timestamp():
            raise ValueError()
    except ValueError:
        return jsonify(error="Choose a valid future date and time."), 400
    clean_phones = [str(x).strip()[:30] for x in phones if str(x).strip()]
    if not clean_phones:
        return jsonify(error="No valid phone numbers."), 400
    with get_db() as conn:
        cur = conn.execute("INSERT INTO scheduled_invites(user_id,meeting_nickname,room_id,phone_numbers,scheduled_at,created_at) VALUES(?,?,?,?,?,?)",
                           (user_id, nickname, room_id, ",".join(clean_phones), dt.isoformat(), datetime.now().isoformat(timespec="seconds")))
    return jsonify(id=cur.lastrowid, message="Schedule reminder saved."), 201

@app.post("/api/chat/send")
def chat_send():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    data = request.get_json(silent=True) or {}
    room_id = str(data.get("room_id", "")).strip()
    message = str(data.get("message", "")).strip()
    if not room_id or not message:
        return jsonify(error="Room ID and message are required."), 400
    if len(message) > 2000:
        return jsonify(error="Message is too long (maximum 2000 characters)."), 400
    with get_db() as conn:
        user = conn.execute("SELECT fullname FROM users WHERE id=?", (user_id,)).fetchone()
        cur = conn.execute(
            "INSERT INTO chat_messages(room_id,user_id,fullname,message,created_at) VALUES(?,?,?,?,?)",
            (room_id, user_id, user["fullname"], message, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        message_id = cur.lastrowid
    return jsonify(message_id=message_id), 201


@app.get("/api/chat/messages")
def chat_messages():
    if not session.get("user_id"):
        return jsonify(error="Login required."), 401
    room_id = request.args.get("room_id", "").strip()
    after_id = request.args.get("after", "0")
    try:
        after_id = max(0, int(after_id))
    except ValueError:
        after_id = 0
    if not room_id:
        return jsonify(error="Room ID is required."), 400
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id,fullname,message,created_at FROM chat_messages WHERE room_id=? AND id>? ORDER BY id LIMIT 100",
            (room_id, after_id)
        ).fetchall()
    return jsonify(messages=[dict(row) for row in rows])


@app.post("/api/transcript/publish")
def transcript_publish():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    data = request.get_json(silent=True) or {}
    room_id = str(data.get("room_id", "")).strip()
    transcript = str(data.get("transcript", "")).strip()
    if not room_id or not transcript:
        return jsonify(error="Room ID and transcript are required."), 400
    if len(transcript) > 5000:
        return jsonify(error="Transcript segment is too long."), 400
    with get_db() as conn:
        user = conn.execute("SELECT fullname FROM users WHERE id=?", (user_id,)).fetchone()
        cur = conn.execute(
            "INSERT INTO transcript_entries(room_id,user_id,fullname,transcript,created_at) VALUES(?,?,?,?,?)",
            (room_id, user_id, user["fullname"], transcript, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        entry_id = cur.lastrowid
    return jsonify(entry_id=entry_id), 201


@app.get("/api/transcript/shared")
def transcript_shared():
    if not session.get("user_id"):
        return jsonify(error="Login required."), 401
    room_id = request.args.get("room_id", "").strip()
    try:
        after_id = max(0, int(request.args.get("after", "0")))
    except ValueError:
        after_id = 0
    if not room_id:
        return jsonify(error="Room ID is required."), 400
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id,user_id,fullname,transcript,created_at FROM transcript_entries WHERE room_id=? AND id>? ORDER BY id LIMIT 100",
            (room_id, after_id)
        ).fetchall()
    return jsonify(transcripts=[dict(row) for row in rows])


@app.get("/api/admin/users")
def registered_users():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(error="Login required."), 401
    with get_db() as conn:
        admin = conn.execute("SELECT is_admin FROM users WHERE id=?", (user_id,)).fetchone()
        if not admin or not admin["is_admin"]:
            return jsonify(error="Admin access required."), 403
        rows = conn.execute("SELECT fullname,username,email,registered_at FROM users ORDER BY id DESC").fetchall()
    return jsonify(users=[dict(row) for row in rows])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

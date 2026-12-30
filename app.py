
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

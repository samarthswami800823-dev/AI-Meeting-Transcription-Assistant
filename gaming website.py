<!DOCTYPE html>
<html lang="mr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>⚡ GAMEZONE - मराठमोळं गेमिंग पोर्टल 🎮</title>
<style>
/* ==========================================
1. GLOBAL & RESET STYLES
========================================== */
* {
margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

:root {
            --bg-dark: #0f1026;
            --card-bg: #1a1c3b;
            --accent-pink: #ff007f;
            --accent-cyan: #00f0ff;
            --accent-yellow: #ffe600;
            --text-light: #ffffff;
            --text-gray: #a0a5c3;
        }

    body {
            background-color: var(--bg-dark);
            color: var(--text-light);
            overflow-x: hidden;
        }

    /* ==========================================
    2. NAVBAR STYLES
    ========================================== */
    .navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 5%;
            background: rgba(26, 28, 59, 0.95);
            backdrop-filter: blur(10px);
            position: sticky;
            top: 0;
            z-index: 1000;
            box-shadow: 0 4px 20px rgba(0, 240, 255, 0.15);
        }

    .logo {
            font-size: 1.8rem;
            font-weight: 900;
            background: linear-gradient(45deg, var(--accent-pink), var(--accent-cyan));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
        }

    .search-box {
            position: relative;
            width: 300px;
        }

    .search-box input {
            width: 100%;
            padding: 10px 15px 10px 40px;
            border-radius: 25px;
            border: 2px solid #2e3267;
            background: #0f1026;
            color: #fff;
            outline: none;
            transition: 0.3s;
        }

    .search-box input:focus {
            border-color: var(--accent-cyan);
            box-shadow: 0 0 10px rgba(0, 240, 255, 0.5);
        }

    .search-box span {
            position: absolute;
            left: 12px;
            top: 50%;
            transform: translateY(-50%);
        }

    .nav-links {
            display: flex;
            list-style: none;
            gap: 20px;
        }

    .nav-links a {
            color: var(--text-light);
            text-decoration: none;
            font-weight: 600;
            transition: 0.3s;
        }

    .nav-links a:hover {
            color: var(--accent-cyan);
            text-shadow: 0 0 8px var(--accent-cyan);
        }

    /* ==========================================
    3. HERO SECTION
========================================== */
    .hero {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 4rem 5%;
            min-height: 70vh;
            background: radial-gradient(circle at 10% 20%, rgba(255, 0, 127, 0.2) 0%, rgba(15, 16, 38, 1) 90%);
        }

    .hero-content {
            max-width: 600px;
        }

    .hero-title {
            font-size: 3.5rem;
            line-height: 1.2;
            margin-bottom: 20px;
            animation: pulseGlow 2s infinite alternate;
        }

    .hero-title span {
            color: var(--accent-yellow);
        }

    .hero-subtitle {
            color: var(--text-gray);
            font-size: 1.2rem;
            margin-bottom: 30px;
        }

    .btn-play {
            padding: 15px 35px;
            font-size: 1.2rem;
            font-weight: bold;
            color: #fff;
            background: linear-gradient(45deg, var(--accent-pink), #8a2be2);
            border: none;
            border-radius: 30px;
            cursor: pointer;
            box-shadow: 0 0 15px rgba(255, 0, 127, 0.6);
            transition: transform 0.3s, box-shadow 0.3s;
        }

        .btn-play:hover {
            transform: scale(1.05);
            box-shadow: 0 0 25px rgba(255, 0, 127, 0.9);
        }

        .hero-emoji {
            font-size: 10rem;
            animation: float 3s ease-in-out infinite;
            filter: drop-shadow(0 0 20px var(--accent-cyan));
        }

        /* ==========================================
           4. CATEGORIES & GAMES SECTION
           ========================================== */
        .main-container {
            padding: 2rem 5%;
        }

        .section-title {
            font-size: 2rem;
            margin-bottom: 25px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .categories {
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
            overflow-x: auto;
            padding-bottom: 10px;
        }

        .cat-btn {
            padding: 10px 20px;
            background: var(--card-bg);
            border: 1px solid #2e3267;
            color: var(--text-light);
            border-radius: 20px;
            cursor: pointer;
            font-weight: 600;
            white-space: nowrap;
            transition: 0.3s;
        }

        .cat-btn:hover, .cat-btn.active {
            background: var(--accent-cyan);
            color: #000;
            box-shadow: 0 0 10px var(--accent-cyan);
        }

        .games-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 25px;
        }

        .game-card {
            background: var(--card-bg);
            border-radius: 15px;
            overflow: hidden;
            border: 1px solid #2e3267;
            transition: transform 0.3s, box-shadow 0.3s;
            position: relative;
        }

        .game-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 10px 25px rgba(0, 240, 255, 0.3);
            border-color: var(--accent-cyan);
        }

        .game-thumb {
            height: 180px;
            background: linear-gradient(135deg, #2b1055, #7597de);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 5rem;
        }

        .game-info {
            padding: 20px;
        }

        .game-title {
            font-size: 1.3rem;
            margin-bottom: 8px;
        }

        .game-meta {
            display: flex;
            justify-content: space-between;
            color: var(--text-gray);
            font-size: 0.9rem;
            margin-bottom: 15px;
        }

        .card-btn {
            width: 100%;
            padding: 10px;
            background: var(--accent-cyan);
            color: #000;
            border: none;
            border-radius: 8px;
            font-weight: bold;
            cursor: pointer;
            transition: 0.3s;
        }

        .card-btn:hover {
            background: var(--accent-pink);
            color: #fff;
        }

        /* ==========================================
           5. GAME MODAL (POPUP Window)
           ========================================== */
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.85);
            z-index: 2000;
            justify-content: center;
            align-items: center;
        }

        .modal-content {
            background: var(--card-bg);
            padding: 30px;
            border-radius: 20px;
            max-width: 500px;
            width: 90%;
            text-align: center;
            position: relative;
            border: 2px solid var(--accent-pink);
            box-shadow: 0 0 30px rgba(255, 0, 127, 0.5);
            animation: popIn 0.3s ease;
        }

        .close-btn {
            position: absolute;
            top: 15px;
            right: 20px;
            font-size: 1.8rem;
            color: var(--text-light);
            cursor: pointer;
        }

        .modal-icon {
            font-size: 4rem;
            margin-bottom: 15px;
        }

        .modal-play-btn {
            margin-top: 20px;
            padding: 12px 30px;
            background: var(--accent-pink);
            color: white;
            border: none;
            border-radius: 20px;
            font-size: 1.1rem;
            cursor: pointer;
            font-weight: bold;
        }

        /* ==========================================
           6. FOOTER
           ========================================== */
        footer {
            background: #08091a;
            padding: 3rem 5% 1.5rem;
            margin-top: 4rem;
            border-top: 10px solid #1a1c3b;
            text-align: center;
        }

        .footer-socials {
            display: flex;
            justify-content: center;
            gap: 20px;
            font-size: 1.8rem;
            margin: 20px 0;
        }

        .footer-socials span {
            cursor: pointer;
            transition: 0.3s;
        }

        .footer-socials span:hover {
            transform: scale(1.3);
        }

        /* ==========================================
           7. ANIMATIONS & RESPONSIVE
           ========================================== */
        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
        }

        @keyframes popIn {
            from { transform: scale(0.7); opacity: 0; }
            to { transform: scale(1); opacity: 1; }
        }

        @media (max-width: 768px) {
            .hero {
                flex-direction: column;
                text-align: center;
            }
            .hero-title { font-size: 2.5rem; }
            .hero-emoji { font-size: 6rem; margin-top: 20px; }
            .navbar { flex-direction: column; gap: 15px; }
            .search-box { width: 100%; }
        }
    </style>
</head>
<body>

    <!-- NAVBAR -->
    <nav class="navbar">
        <div class="logo">🎮 GAMEZONE</div>
        <div class="search-box">
            <span>🔍</span>
            <input type="text" id="searchInput" onkeyup="searchGames()" placeholder="गेम शोधा (उदा. Racing, Space)...">
        </div>
        <ul class="nav-links">
            <li><a href="#home">होम 🏠</a></li>
            <li><a href="#games">गेम्स 🕹️</a></li>
            <li><a href="#trending">ट्रेंडिंग 🔥</a></li>
        </ul>
    </nav>

    <!-- HERO SECTION -->
    <section class="hero" id="home">
        <div class="hero-content">
            <h1 class="hero-title">अमर्याद गेम्सचा <span>आनंद घ्या!</span> 🚀</h1>
            <p class="hero-subtitle">तुमचे आवडते Action, Racing, Arcade आणि Puzzle गेम्स आता एकाच ठिकाणी मोफत खेळा!</p>
            <button class="btn-play" onclick="scrollToGames()">आत्ताच खेळा 🎯</button>
        </div>
        <div class="hero-emoji">👾</div>
    </section>

    <!-- MAIN GAMES SECTION -->
    <div class="main-container" id="games">
        <h2 class="section-title">🕹️ सर्व लोकप्रिय गेम्स</h2>
        
        <!-- CATEGORIES FILTER -->
        <div class="categories">
            <button class="cat-btn active" onclick="filterCategory('all', this)">सर्व (All)</button>
            <button class="cat-btn" onclick="filterCategory('Action', this)">⚔️ Action</button>
            <button class="cat-btn" onclick="filterCategory('Racing', this)">🏎️ Racing</button>
            <button class="cat-btn" onclick="filterCategory('Puzzle', this)">🧩 Puzzle</button>
            <button class="cat-btn" onclick="filterCategory('Sci-Fi', this)">🚀 Sci-Fi</button>
        </div>

        <!-- GAMES GRID -->
        <div class="games-grid" id="gamesGrid">
            <!-- JavaScript द्वारे गेम कार्ड्स लोड होतील -->
        </div>
    </div>

    <!-- GAME DETAILS MODAL (POPUP) -->
    <div class="modal" id="gameModal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeModal()">&times;</span>
            <div class="modal-icon" id="modalIcon">🎮</div>
            <h2 id="modalTitle">Game Title</h2>
            <p id="modalCategory" style="color: var(--accent-cyan); margin: 10px 0;"></p>
            <p id="modalDesc" style="color: var(--text-gray);"></p>
            <button class="modal-play-btn" onclick="startGame()">गेम सुरू करा ➔</button>
        </div>
    </div>

    <!-- FOOTER -->
    <footer>
        <h2>🎮 GAMEZONE MARATHI</h2>
        <p style="color: var(--text-gray); margin-top: 5px;">उत्कृष्ट गेमिंग अनुभवासाठी बनवलेले पोर्टल.</p>
        <div class="footer-socials">
            <span>🌐</span>
            <span>📱</span>
            <span>💬</span>
            <span>❤️</span>
        </div>
        <p style="color: var(--text-gray); font-size: 0.8rem;">© 2026 GAMEZONE. सर्व हक्क राखीव.</p>
    </footer>

    <!-- JAVASCRIPT LOGIC -->
    <script>
        // गेम डेटाबेस (Game Data Array)
        const gamesData = [
            { id: 1, title: "Space Shooter", category: "Sci-Fi", icon: "🚀", rating: "★ 4.8", desc: "अंतराळात शत्रूच्या जहाजांना नष्ट करा आणि नवीन रेकॉर्ड बनवा!" },
            { id: 2, title: "Cyber Racer", category: "Racing", icon: "🏎️", rating: "★ 4.5", desc: "हाय-स्पीड सायबर शहरात वेगवान कार चालवण्याचा थरार अनुभवा." },
            { id: 3, title: "Ninja Blade", category: "Action", icon: "⚔️", rating: "★ 4.9", desc: "आपल्या तलवारबाजीच्या कौशल्याने शत्रूंना पराभूत करा." },
            { id: 4, title: "Block Puzzle", category: "Puzzle", icon: "🧩", rating: "★ 4.3", desc: "रंगीबेरंगी ठोकळे जोडून आपले दिमाग तेज करा." },
            { id: 5, title: "Zombie Run", category: "Action", icon: "🧟", rating: "★ 4.6", desc: "झॉम्बींपासून वाचण्यासाठी शक्य तितके वेगाने पळा!" },
            { id: 6, title: "Galaxy Quest", category: "Sci-Fi", icon: "🛸", rating: "★ 4.7", desc: "नवीन ग्रहांचा शोध घ्या आणि परकीय जीवांचा सामना करा." }
        ];

        // गेम ग्रिड रेंडर करणे (Render Games)
        function renderGames(games) {
            const grid = document.getElementById('gamesGrid');
            grid.innerHTML = '';

            if (games.length === 0) {
                grid.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-gray);">कोणताही गेम सापडला नाही! 😞</p>`;
                return;
            }

            games.forEach(game => {
                const card = document.createElement('div');
                card.className = 'game-card';
                card.innerHTML = `
                    <div class="game-thumb">${game.icon}</div>
                    <div class="game-info">
                        <div class="game-title">${game.title}</div>
                        <div class="game-meta">
                            <span>📂 ${game.category}</span>
                            <span>${game.rating}</span>
                        </div>
                        <button class="card-btn" onclick="openModal(${game.id})">माहिती / खेळा 🎮</button>
                    </div>
                `;
                grid.appendChild(card);
            });
        }

        // गेम फिल्टर करणे (Category Filter)
        function filterCategory(cat, btnElement) {
            // सर्व बटन्सचा active क्लास काढणे
            document.querySelectorAll('.cat-btn').forEach(btn => btn.classList.remove('active'));
            btnElement.classList.add('active');

            if (cat === 'all') {
                renderGames(gamesData);
            } else {
                const filtered = gamesData.filter(g => g.category === cat);
                renderGames(filtered);
            }
        }

        // गेम शोधणे (Search Logic)
        function searchGames() {
            const term = document.getElementById('searchInput').value.toLowerCase();
            const filtered = gamesData.filter(g => 
                g.title.toLowerCase().includes(term) || 
                g.category.toLowerCase().includes(term)
            );
            renderGames(filtered);
        }

        // मोडल/पॉपअप ओपन करणे (Open Modal)
        function openModal(id) {
            const game = gamesData.find(g => g.id === id);
            if (game) {
                document.getElementById('modalIcon').innerText = game.icon;
                document.getElementById('modalTitle').innerText = game.title;
                document.getElementById('modalCategory').innerText = `कॅटेगरी: ${game.category} | ${game.rating}`;
                document.getElementById('modalDesc').innerText = game.desc;
                document.getElementById('gameModal').style.display = 'flex';
            }
        }

        // मोडल बंद करणे (Close Modal)
        function closeModal() {
            document.getElementById('gameModal').style.display = 'none';
        }

        // गेम सुरू करण्याचा अलर्ट (Play Action)
        function startGame() {
            alert('🎮 गेम लोड होत आहे... आनंदाने खेळा!');
            closeModal();
        }

        // गेम विभागाकडे स्क्रोल करणे
        function scrollToGames() {
            document.getElementById('games').scrollIntoView({ behavior: 'smooth' });
        }

        // सुरुवातीला सर्व गेम्स दाखवणे
        window.onload = () => {
            renderGames(gamesData);
        };
    </script>
</body>
</html>
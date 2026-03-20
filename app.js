const page = document.body.dataset.page;

const categories = [
  "All Categories", "Music", "Sports", "Gaming", "News & Politics", "Entertainment", "Science & Tech",
  "Education", "People & Blogs", "Film & Animation", "Howto & Style", "Comedy", "Travel & Events",
  "Autos & Vehicles", "Pets & Animals", "Nonprofits & Activism"
];

const regions = [
  "United States","India","United Kingdom","Canada","Australia","Germany","France","Japan","South Korea","Brazil",
  "Mexico","Spain","Italy","Netherlands","Turkey","Indonesia","Philippines","Singapore","Malaysia","Thailand",
  "UAE","Saudi Arabia","South Africa","Nigeria","Egypt","Pakistan","Bangladesh","Argentina","Chile","Colombia","Vietnam"
];

const db = {
  get(key, fallback) {
    const v = localStorage.getItem(key);
    return v ? JSON.parse(v) : fallback;
  },
  set(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  }
};

function todayKey() {
  return new Date().toISOString().slice(0, 10);
}

function seedData() {
  if (!localStorage.getItem("tp_users")) db.set("tp_users", ["demo@trendpulse.ai"]);
  if (!localStorage.getItem("tp_admins")) db.set("tp_admins", ["admin@trendpulse.ai", "owner@trendpulse.ai"]);
  if (!localStorage.getItem("tp_plan")) db.set("tp_plan", "normal");
  if (!localStorage.getItem("tp_usage")) db.set("tp_usage", { date: todayKey(), refresh: 0, charts: 0, channels: 0, feed: 0 });
  if (!localStorage.getItem("tp_bookmarks")) db.set("tp_bookmarks", []);
}
seedData();

if (page === "intro") {
  const c = document.getElementById("trendCanvas");
  const ctx = c.getContext("2d");
  function resize() {
    c.width = innerWidth;
    c.height = innerHeight;
  }
  resize();
  addEventListener("resize", resize);

  let t = 0;
  const draw = () => {
    t += 0.01;
    ctx.fillStyle = "rgba(6,7,12,0.22)";
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = "#ff2c2c";
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 0; x < c.width; x += 8) {
      const base = c.height - 90 - (x / c.width) * (c.height * 0.65);
      const y = base + Math.sin(x * 0.02 + t * 10) * 22;
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    requestAnimationFrame(draw);
  };
  draw();

  setTimeout(() => location.href = "landing.html", 5000);
}

if (page === "auth") {
  const tabs = document.querySelectorAll(".tabs button");
  const login = document.getElementById("loginForm");
  const signup = document.getElementById("signupForm");
  const msg = document.getElementById("authMessage");

  tabs.forEach(btn => btn.onclick = () => {
    tabs.forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    login.classList.toggle("hidden", btn.dataset.tab !== "login");
    signup.classList.toggle("hidden", btn.dataset.tab !== "signup");
    msg.textContent = "";
  });

  login.onsubmit = e => {
    e.preventDefault();
    const email = login.querySelector("input[type=email]").value.trim().toLowerCase();
    db.set("tp_profile", { name: email.split("@")[0], email, role: "user" });
    msg.textContent = "Login successful. Redirecting to dashboard...";
    setTimeout(() => location.href = "dashboard.html", 800);
  };

  document.getElementById("googleLogin").onclick = () => {
    db.set("tp_profile", { name: "Google User", email: "google.user@gmail.com", role: "user" });
    msg.textContent = "Google sign-in simulated. Redirecting...";
    setTimeout(() => location.href = "dashboard.html", 800);
  };

  signup.onsubmit = e => {
    e.preventDefault();
    const name = document.getElementById("fullName").value.trim();
    const email = document.getElementById("signupEmail").value.trim().toLowerCase();
    const pwd = document.getElementById("signupPassword").value;
    const strong = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$/.test(pwd);
    if (!strong) {
      msg.textContent = "Password must include upper, lower, number, symbol, and 8+ characters.";
      return;
    }
    const users = db.get("tp_users", []);
    if (!users.includes(email)) users.push(email);
    db.set("tp_users", users);
    db.set("tp_profile", { name, email, role: "user" });
    msg.textContent = "Account created. Redirecting to dashboard...";
    setTimeout(() => location.href = "dashboard.html", 800);
  };
}

function resetDailyUsageIfNeeded() {
  const usage = db.get("tp_usage", {});
  if (usage.date !== todayKey()) db.set("tp_usage", { date: todayKey(), refresh: 0, charts: 0, channels: 0, feed: 0 });
}

if (page === "dashboard") {
  resetDailyUsageIfNeeded();
  const regionSelect = document.getElementById("regionSelect");
  const categorySelect = document.getElementById("categorySelect");
  const categoryMenu = document.getElementById("categoryMenu");
  regions.forEach(r => regionSelect.add(new Option(`In ${r}`, r)));
  categories.forEach(c => {
    categorySelect.add(new Option(c, c));
    const a = document.createElement("a");
    a.textContent = c;
    categoryMenu.appendChild(a);
  });
  regionSelect.value = "India";
  categorySelect.value = "Sports";

  const refreshBtn = document.getElementById("refreshBtn");
  const durationSelect = document.getElementById("durationSelect");
  const kpis = document.getElementById("kpis");
  const grid = document.getElementById("videoGrid");
  const feedTitle = document.getElementById("feedTitle");
  const loadState = document.getElementById("loadState");

  function makeMockVideos() {
    return Array.from({ length: 8 }, (_, i) => ({
      id: Date.now() + i,
      title: `${categorySelect.value} highlight #${i + 1}`,
      channel: `${categorySelect.value} Channel ${i + 1}`,
      views: `${(Math.random() * 9 + 1).toFixed(1)}M`,
      age: `${Math.ceil(Math.random() * Number(durationSelect.value))}d ago`,
      type: i % 3 ? "Video" : "Short"
    }));
  }

  function updateKpis(videos) {
    const totalViews = videos.reduce((acc, v) => acc + parseFloat(v.views), 0).toFixed(1);
    kpis.innerHTML = `
      <article><h3>${videos.length}</h3><p>Top ${categorySelect.value} videos in ${regionSelect.value}</p></article>
      <article><h3>${totalViews}M</h3><p>Total views (sample feed)</p></article>
      <article><h3>${Math.floor(Math.random() * 3) + 1}m ${(Math.random() * 59 | 0)}s</h3><p>Average duration</p></article>
      <article><h3>${videos[0]?.channel || '-'}</h3><p>Top channel</p></article>
    `;
  }

  function renderVideos(videos) {
    grid.innerHTML = "";
    videos.forEach(v => {
      const card = document.createElement("article");
      card.className = "video";
      card.innerHTML = `
        <div class="thumb"></div>
        <div class="body">
          <h4>${v.title}</h4>
          <p>${v.channel}</p>
          <div class="meta"><span>👁 ${v.views}</span><span>⏱ ${v.age}</span><span>${v.type}</span></div>
          <button class="btn full" data-id="${v.id}">Bookmark</button>
        </div>
      `;
      card.querySelector("button").onclick = () => {
        const bm = db.get("tp_bookmarks", []);
        bm.push(v);
        db.set("tp_bookmarks", bm);
        card.querySelector("button").textContent = "Bookmarked";
      };
      grid.appendChild(card);
    });
  }

  refreshBtn.onclick = () => {
    resetDailyUsageIfNeeded();
    const usage = db.get("tp_usage", {});
    const plan = db.get("tp_plan", "normal");
    const maxRefresh = plan === "pro" ? 6 : 3;

    if (usage.refresh >= maxRefresh) {
      loadState.textContent = `Refresh limit reached (${maxRefresh}/${maxRefresh})`;
      return;
    }
    if (usage.feed >= 3) {
      loadState.textContent = "Videos/Shorts API cap reached (3).";
      return;
    }

    usage.refresh += 1;
    usage.feed += 1;
    usage.charts = Math.min(2, usage.charts + 1);
    usage.channels = Math.min(2, usage.channels + 1);
    db.set("tp_usage", usage);

    const videos = makeMockVideos();
    feedTitle.textContent = `${categorySelect.value} — Top 20`;
    updateKpis(videos);
    renderVideos(videos);
    loadState.textContent = `Data loaded • refresh ${usage.refresh}/${maxRefresh}`;
  };

  refreshBtn.click();
}

if (page === "admin") {
  const adminEmails = db.get("tp_admins", []);
  const emailList = document.getElementById("adminEmails");
  const current = db.get("tp_profile", { email: "admin@trendpulse.ai" });

  if (!adminEmails.includes(current.email)) {
    document.querySelector(".simple-wrap").innerHTML = `<h1>Access Denied</h1><p>${current.email} is not listed as admin in database.</p>`;
  } else {
    emailList.innerHTML = adminEmails.map(e => `<li>${e}</li>`).join("");

    const users = db.get("tp_users", []);
    const userList = document.getElementById("userList");
    const renderUsers = () => {
      userList.innerHTML = users.map((u, i) => `<li>${u} <button data-i="${i}">Delete</button></li>`).join("");
      userList.querySelectorAll("button").forEach(b => b.onclick = () => {
        users.splice(Number(b.dataset.i), 1);
        db.set("tp_users", users);
        renderUsers();
      });
    };
    renderUsers();

    document.getElementById("addUserForm").onsubmit = e => {
      e.preventDefault();
      const v = document.getElementById("newUserEmail").value.trim().toLowerCase();
      if (v && !users.includes(v)) users.push(v);
      db.set("tp_users", users);
      e.target.reset();
      renderUsers();
    };

    document.getElementById("apiForm").onsubmit = e => {
      e.preventDefault();
      db.set("tp_api_key", document.getElementById("apiInput").value.trim());
      document.getElementById("apiStatus").textContent = "API key saved to database.";
      e.target.reset();
    };

    const usage = db.get("tp_usage", {});
    document.getElementById("usageStats").innerHTML = `
      <span>Refresh used: ${usage.refresh ?? 0}</span>
      <span>Chart calls: ${usage.charts ?? 0}/2</span>
      <span>Channel calls: ${usage.channels ?? 0}/2</span>
      <span>Video/Short calls: ${usage.feed ?? 0}/3</span>
    `;
  }
}

if (page === "settings") {
  resetDailyUsageIfNeeded();
  const profile = db.get("tp_profile", null);
  const usage = db.get("tp_usage", {});
  const planSelect = document.getElementById("planSelect");
  planSelect.value = db.get("tp_plan", "normal");
  const refreshInfo = document.getElementById("refreshInfo");

  function renderUsage() {
    const plan = planSelect.value;
    const max = plan === "pro" ? 6 : 3;
    const remain = Math.max(0, max - (db.get("tp_usage", {}).refresh || 0));
    refreshInfo.textContent = `${remain} refreshes left today (${max} total for ${plan} plan).`;
  }

  planSelect.onchange = () => {
    db.set("tp_plan", planSelect.value);
    renderUsage();
  };

  document.getElementById("profileInfo").textContent = profile
    ? `${profile.name} (${profile.email}) • Role: ${profile.role}`
    : "No active profile found.";

  const bookmarks = db.get("tp_bookmarks", []);
  document.getElementById("bookmarkList").innerHTML = bookmarks.length
    ? bookmarks.slice(-8).reverse().map(b => `<li>${b.title}</li>`).join("")
    : "<li>No bookmarks yet.</li>";

  renderUsage();
}

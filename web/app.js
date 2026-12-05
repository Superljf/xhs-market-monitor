(function () {
  const topicBox = document.getElementById("topic-filters");
  const sentimentBox = document.getElementById("sentiment-filters");
  const rows = document.getElementById("rows");
  const refreshBtn = document.getElementById("refresh");
  const statusEl = document.getElementById("status");
  const buzzVibe = document.getElementById("buzz-vibe");
  const buzzTags = document.getElementById("buzz-tags");
  const buzzHot = document.getElementById("buzz-hot");
  const queryInput = document.getElementById("query");

  // 股市/债券常见讨论词，用来从标题和要点里抽出「在聊什么」
  const THEME_WORDS = [
    "A股", "沪指", "创业板", "北向", "红利", "白酒", "银行", "券商", "半导体", "新能源",
    "成长", "反弹", "跳水", "洗盘", "满仓", "空仓", "抄底", "护盘", "定投", "指数",
    "美股", "纳指", "英伟达", "AI", "外盘", "港股", "黄金", "美元",
    "债市", "国债", "债基", "短债", "理财", "纯债", "信用债", "转债", "赎回", "久期",
    "流动性", "资金面", "融资", "ETF", "逆回购", "货基",
  ];

  let snapshot = window.XHS_SNAPSHOT || { notes: [], snapshot_at: "", disclaimer: "" };
  let notes = [];
  let topicSets = {};
  let topic = "all";
  let sentiment = "all";
  let query = "";
  let refreshing = false;

  function setStatus(text, kind) {
    if (!statusEl) return;
    statusEl.textContent = text || "";
    statusEl.dataset.kind = kind || "";
  }

  function countBy(list, key) {
    return list.reduce((acc, n) => {
      const value = n[key] || "未标注";
      acc[value] = (acc[value] || 0) + 1;
      return acc;
    }, {});
  }

  function buildTopicSets(list) {
    return {
      all: list,
      a: list.filter((n) => (n.topics || []).some((t) => t.includes("A股"))),
      us: list.filter((n) => (n.topics || []).some((t) => t.includes("美股"))),
      bond: list.filter((n) => (n.topics || []).some((t) => t.includes("债"))),
      liq: list.filter((n) => (n.topics || []).some((t) => t.includes("流动性"))),
    };
  }

  function pillClass(s) {
    if (s === "偏多") return "pill bull";
    if (s === "偏空") return "pill bear";
    return "pill";
  }

  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function rebuildFilters() {
    const sentiments = countBy(notes, "sentiment");
    topicBox.innerHTML = "";
    sentimentBox.innerHTML = "";

    function button(box, value, label, count, group) {
      const el = document.createElement("button");
      el.type = "button";
      el.dataset.value = value;
      el.dataset.group = group;
      el.textContent = label + " " + count;
      box.appendChild(el);
    }

    button(topicBox, "all", "全部主题", notes.length, "topic");
    button(topicBox, "a", "A股", topicSets.a.length, "topic");
    button(topicBox, "us", "美股/外盘", topicSets.us.length, "topic");
    button(topicBox, "bond", "债市/国债", topicSets.bond.length, "topic");
    button(topicBox, "liq", "流动性", topicSets.liq.length, "topic");

    button(sentimentBox, "all", "全部情绪", notes.length, "sentiment");
    ["偏多", "观望", "偏空", "中性"].forEach((name) => {
      if (sentiments[name]) button(sentimentBox, name, name, sentiments[name], "sentiment");
    });
  }

  function filtered() {
    const q = query.trim().toLowerCase();
    return notes.filter((n) => {
      if (topic !== "all" && !(topicSets[topic] || []).includes(n)) return false;
      if (sentiment !== "all" && n.sentiment !== sentiment) return false;
      if (q) {
        const hay = [n.title, n.author, n.summary].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function topEntries(counter, limit) {
    return Object.keys(counter)
      .map((key) => [key, counter[key]])
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "zh"))
      .slice(0, limit);
  }

  function extractThemes(list) {
    const counter = {};
    list.forEach((n) => {
      const text = [n.title, n.summary, (n.topics || []).join(" ")].join(" ");
      THEME_WORDS.forEach((word) => {
        if (text.indexOf(word) >= 0) counter[word] = (counter[word] || 0) + 1;
      });
      (n.topics || []).forEach((t) => {
        counter[t] = (counter[t] || 0) + 1;
      });
    });
    return topEntries(counter, 12);
  }

  function buildVibe(list, themes, sentiments) {
    if (!list.length) return "当前没有可分析的笔记。配置接口后点刷新，看看社区在聊股市、债券什么。";
    const total = list.length;
    const topTheme = themes[0] ? themes[0][0] : "行情";
    const second = themes[1] ? themes[1][0] : "";
    const bear = sentiments["偏空"] || 0;
    const wait = sentiments["观望"] || 0;
    const bull = sentiments["偏多"] || 0;
    let mood = "观望偏多";
    if (bear >= wait && bear >= bull) mood = "偏谨慎/偏空";
    else if (bull > bear && bull >= wait) mood = "偏乐观";
    else if (wait >= bear && wait >= bull) mood = "观望为主";
    const talk = second ? "「" + topTheme + "」「" + second + "」" : "「" + topTheme + "」";
    return (
      "这批 " + total + " 条公开笔记里，大家讨论较多的是 " + talk +
      "，整体情绪" + mood +
      "。下面标签可点，用来筛选标题和要点里出现的词。"
    );
  }

  function renderBuzz() {
    if (!buzzVibe || !buzzTags || !buzzHot) return;
    const sentiments = countBy(notes, "sentiment");
    const themes = extractThemes(notes);
    buzzVibe.textContent = buildVibe(notes, themes, sentiments);
    buzzTags.innerHTML = themes
      .map(([word, count]) =>
        '<button type="button" class="buzz-tag" data-word="' +
        escapeHtml(word) +
        '">' +
        escapeHtml(word) +
        "<strong>" +
        count +
        "</strong></button>"
      )
      .join("");

    const hot = notes
      .slice()
      .sort((a, b) => (b.likes || 0) - (a.likes || 0) || String(b.published || "").localeCompare(String(a.published || "")))
      .slice(0, 5);
    buzzHot.innerHTML = hot
      .map((n) => {
        const title = n.url
          ? '<a href="' + escapeHtml(n.url) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + "</a>"
          : escapeHtml(n.title);
        return "<li>" + title + " · " + escapeHtml(n.sentiment || "未标注") + " · 赞 " + escapeHtml(n.likes || 0) + "</li>";
      })
      .join("");
  }

  function renderMeta() {
    const sentiments = countBy(notes, "sentiment");
    const snapshotLabel = (snapshot.snapshot_at || "").replace("T", " ").replace("+08:00", " 亚洲/上海");
    document.getElementById("summary").textContent =
      (snapshotLabel ? "快照时间：" + snapshotLabel + "。" : "") +
      "收录 " + notes.length + " 条公开笔记，看社区在聊股市、债券什么。" +
      (snapshot.disclaimer ? " " + snapshot.disclaimer : "");

    const metrics = [
      ["公开笔记", String(notes.length)],
      ["讨论主题词", String(extractThemes(notes).length)],
      ["观望", String(sentiments["观望"] || 0)],
      ["偏空", String(sentiments["偏空"] || 0)],
    ];
    document.getElementById("metrics").innerHTML = metrics
      .map(([label, value]) => '<div class="metric"><strong>' + value + "</strong><span>" + label + "</span></div>")
      .join("");
  }

  function renderTable() {
    topicBox.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.value === topic)));
    sentimentBox.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.value === sentiment)));
    const list = filtered();
    rows.innerHTML = list
      .map((n) => {
        const title = n.url
          ? '<a href="' + escapeHtml(n.url) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + "</a>"
          : escapeHtml(n.title);
        return (
          "<tr>" +
          "<td>" + title + "</td>" +
          '<td class="author">' + escapeHtml(n.author) + "</td>" +
          "<td>" + escapeHtml(n.published) + "</td>" +
          '<td><span class="' + pillClass(n.sentiment) + '">' + escapeHtml(n.sentiment) + "</span></td>" +
          '<td class="num">' + escapeHtml(n.likes) + "</td>" +
          '<td class="summary">' + escapeHtml(n.summary) + "</td>" +
          "</tr>"
        );
      })
      .join("");
  }

  function applySnapshot(data) {
    snapshot = data || { notes: [], snapshot_at: "", disclaimer: "" };
    notes = Array.isArray(snapshot.notes) ? snapshot.notes : [];
    topicSets = buildTopicSets(notes);
    if (topic !== "all" && !(topicSets[topic] || []).length) topic = "all";
    if (sentiment !== "all" && !notes.some((n) => n.sentiment === sentiment)) sentiment = "all";
    rebuildFilters();
    renderMeta();
    renderBuzz();
    renderTable();
  }

  async function localApiReady() {
    try {
      const res = await fetch("/api/health", { method: "GET" });
      if (!res.ok) return false;
      const payload = await res.json();
      return !!(payload && payload.ok);
    } catch (err) {
      return false;
    }
  }

  async function refreshFromApi() {
    if (refreshing) return;
    refreshing = true;
    if (refreshBtn) {
      refreshBtn.disabled = true;
      refreshBtn.textContent = "刷新中";
    }
    setStatus("正在追加本地样板…", "info");
    try {
      const res = await fetch("/api/refresh", { method: "POST" });
      const payload = await res.json().catch(function () {
        return { ok: false, error: "返回无法解析，请确认用 python scripts/serve.py 打开本页" };
      });
      if (!res.ok || !payload.ok) {
        throw new Error(payload.error || ("刷新失败（HTTP " + res.status + "）"));
      }
      window.XHS_SNAPSHOT = payload.data;
      applySnapshot(payload.data);
      setStatus(payload.message || "样板已更新。", "ok");
    } catch (err) {
      setStatus(String((err && err.message) || err), "error");
    } finally {
      refreshing = false;
      if (refreshBtn) {
        refreshBtn.disabled = false;
        refreshBtn.textContent = "刷新";
      }
    }
  }

  async function setupLocalRefresh() {
    if (!refreshBtn) return;
    const ready = await localApiReady();
    if (!ready) {
      refreshBtn.hidden = true;
      setStatus("请用 python scripts/serve.py 本地打开后再刷新。", "info");
      return;
    }
    refreshBtn.hidden = false;
    refreshBtn.addEventListener("click", refreshFromApi);
  }

  topicBox.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    topic = btn.dataset.value;
    renderTable();
  });
  sentimentBox.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    sentiment = btn.dataset.value;
    renderTable();
  });
  queryInput.addEventListener("input", (e) => {
    query = e.target.value;
    renderTable();
  });
  document.getElementById("reset").addEventListener("click", () => {
    topic = "all";
    sentiment = "all";
    query = "";
    queryInput.value = "";
    renderTable();
  });
  buzzTags.addEventListener("click", (e) => {
    const btn = e.target.closest(".buzz-tag");
    if (!btn) return;
    query = btn.dataset.word || "";
    queryInput.value = query;
    renderTable();
  });
  applySnapshot(snapshot);
  setupLocalRefresh();
})();

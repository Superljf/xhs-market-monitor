(function () {
  const topicBox = document.getElementById("topic-filters");
  const sentimentBox = document.getElementById("sentiment-filters");
  const rows = document.getElementById("rows");
  const refreshBtn = document.getElementById("refresh");
  const statusEl = document.getElementById("status");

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

  function renderMeta() {
    const sentiments = countBy(notes, "sentiment");
    const snapshotLabel = (snapshot.snapshot_at || "").replace("T", " ").replace("+08:00", " 亚洲/上海");
    document.getElementById("summary").textContent =
      (snapshotLabel ? "快照时间：" + snapshotLabel + "。" : "") +
      "收录 " + notes.length + " 条公开笔记，可按主题和情绪筛选。" +
      (snapshot.disclaimer ? " " + snapshot.disclaimer : "");

    const metrics = [
      ["公开笔记", String(notes.length)],
      ["个人/自媒体", String(notes.filter((n) => n.account_type === "个人" || n.account_type === "自媒体").length)],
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
    setStatus("正在拉取最新快照…", "info");
    try {
      const res = await fetch("/api/refresh", { method: "POST" });
      const payload = await res.json().catch(function () {
        return { ok: false, error: "接口返回无法解析，请确认用 python scripts/serve.py 打开本页" };
      });
      if (!res.ok || !payload.ok) {
        throw new Error(payload.error || ("刷新失败（HTTP " + res.status + "）"));
      }
      window.XHS_SNAPSHOT = payload.data;
      applySnapshot(payload.data);
      setStatus(payload.message || "已更新。", "ok");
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
  document.getElementById("query").addEventListener("input", (e) => {
    query = e.target.value;
    renderTable();
  });
  document.getElementById("reset").addEventListener("click", () => {
    topic = "all";
    sentiment = "all";
    query = "";
    document.getElementById("query").value = "";
    renderTable();
  });
  applySnapshot(snapshot);
  setupLocalRefresh();
})();

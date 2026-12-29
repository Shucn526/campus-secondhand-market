const APP_CONFIG = window.COURSE_CONFIG,
  $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const state = {
  records: [],
  orders: [],
  logs: [],
  online: false,
  page: 1,
  pageSize: 6,
  search: "",
  category: "all",
  status: "all",
  busy: false,
};//核心数据仓库
let toastTimer;
const palette = [
  "#0f74b8",
  "#10b981",
  "#f59e0b",
  "#8b5cf6",
  "#ec4899",
  "#06b6d4",
];//主题色配置
const statusColors = ["#f59e0b", "#0f74b8", "#10b981", "#f43f5e"];

function toast(s) {
  const t = $("#toast");
  t.textContent = s;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2400);
}//弹出消息提示2.4ms消失
function escapeHtml(s) {
  return String(s ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
}
function formatCurrency(n) {
  return "¥" + (Math.round(Number(n || 0) * 100) / 100).toFixed(2);
}//价格
function cacheState() {
  localStorage.setItem(
    "course-data-" + APP_CONFIG.id,
    JSON.stringify(state.records),
  );
  localStorage.setItem(
    "course-orders-" + APP_CONFIG.id,
    JSON.stringify(state.orders),
  );
}
function createSeedRecords() {
  return APP_CONFIG.records.map((r, i) => ({
    condition_level: "九成新",
    original_price: Number(r.value) * 2,
    location: "校内当面交易",
    contact: "",
    views: 0,
    ...r,
    id: i + 1,
  }));
}
function createSeedOrders() {
  return [
    {
      id: 2,
      order_no: "DD20261207002",
      record_id: 7,
      title: "收纳整理箱",
      buyer_name: "陈晨",
      seller_name: "周杰",
      amount: 184,
      status: "已完成",
      order_date: "2026-12-07",
      note: "宿舍楼下自提",
    },
    {
      id: 1,
      order_no: "DD20261203001",
      record_id: 3,
      title: "宿舍台灯",
      buyer_name: "孙悦",
      seller_name: "王可",
      amount: 92,
      status: "已完成",
      order_date: "2026-12-03",
      note: "当面验收完成",
    },
  ];
}

async function loadRecords() {
  try {
    const [rRes, oRes, lRes] = await Promise.all([
      fetch("/api/records"),
      fetch("/api/orders"),
      fetch("/api/logs"),
    ]);
    if (!rRes.ok || !oRes.ok) throw Error("offline");
    state.records = (await rRes.json()).records;
    state.orders = (await oRes.json()).orders;
    state.logs = lRes.ok ? (await lRes.json()).logs : [];
    state.online = true;
    cacheState();
  } catch (e) {
    state.online = false;
    try {
      state.records =
        JSON.parse(
          localStorage.getItem("course-data-" + APP_CONFIG.id) || "null",
        ) || createSeedRecords();
    } catch (_) {
      state.records = createSeedRecords();
    }
    try {
      state.orders =
        JSON.parse(
          localStorage.getItem("course-orders-" + APP_CONFIG.id) || "null",
        ) || createSeedOrders();
    } catch (_) {
      state.orders = createSeedOrders();
    }
    state.logs = [
      {
        action: "浏览器演示",
        target_code: "LOCAL",
        detail: "未连接 Python 后端，使用 localStorage 缓存数据",
        created_at: new Date().toLocaleString(),
      },
    ];
  }
  updateMode();
  renderAll();
}

function updateMode() {
  $("#modeText").textContent = state.online
    ? "SQLite 后端已连接"
    : "浏览器演示模式";
  $("#settingMode").textContent = state.online
    ? "SQLite 持久化后端（6 表）"
    : "浏览器 localStorage";
}

function getFilteredRecords() {
  const q = state.search.trim().toLowerCase();
  return state.records.filter(
    (r) =>
      (!q ||
        [r.title, r.person, r.code, r.category, r.note, r.location].some((v) =>
          String(v ?? "")
            .toLowerCase()
            .includes(q),
        )) &&
      (state.category === "all" || r.category === state.category) &&
      (state.status === "all" || r.status === state.status),
  );
}

function computeStats() {
  const list = state.records;
  return {
    total: list.length,
    onSale: list.filter((r) => r.status === "出售中").length,
    pending: list.filter((r) => r.status === "待审核").length,
    done: list.filter((r) => r.status === "已售出").length,
    value:
      Math.round(list.reduce((s, r) => s + Number(r.value || 0), 0) * 100) /
      100,
  };
}

function renderMetrics() {
  const s = computeStats();
  const cards = [
    ["▤", "商品总数", s.total, "件"],
    ["◷", "出售中商品", s.onSale, "件"],
    ["✓", "已售出商品", s.done, "件"],
    ["Σ", "挂牌总金额", s.value, "元"],
  ];
  $("#metrics").innerHTML = cards
    .map(
      (x) =>
        `<article class="metric"><span>${x[0]}</span><div><small>${x[1]}</small><strong>${x[2]}</strong></div><em>${x[3]}</em></article>`,
    )
    .join("");
}

function renderRecordCells(r, detail = false) {
  const sub = detail
    ? `<small class="record-sub">${escapeHtml(r.condition_level || "九成新")} · ${escapeHtml(r.location || "校内交易")}</small>`
    : "";
  return `<td>${escapeHtml(r.code)}</td><td class="record-title">${escapeHtml(r.title)}${sub}</td><td>${escapeHtml(r.person)}</td><td>${escapeHtml(r.category)}</td><td><span class="status s${APP_CONFIG.statuses.indexOf(r.status)}">${escapeHtml(r.status)}</span></td>${detail ? `<td>${escapeHtml(r.date)}</td><td><span class="price">${formatCurrency(r.value)}</span></td><td><button class="action-btn" data-action="view" data-id="${r.id}">查看</button><button class="action-btn" data-action="edit" data-id="${r.id}">编辑</button><button class="action-btn delete" data-action="delete" data-id="${r.id}">删除</button></td>` : `<td><span class="price">${formatCurrency(r.value)}</span></td>`}`;
}

function renderRecent() {
  $("#recentBody").innerHTML =
    state.records
      .slice(0, 5)
      .map((r) => "<tr>" + renderRecordCells(r) + "</tr>")
      .join("") ||
    '<tr><td colspan="6" style="text-align:center;padding:30px">暂无商品记录</td></tr>';
}

function renderRecords() {
  const list = getFilteredRecords(),
    pages = Math.max(1, Math.ceil(list.length / state.pageSize));
  state.page = Math.min(state.page, pages);
  const start = (state.page - 1) * state.pageSize,
    page = list.slice(start, start + state.pageSize);
  $("#recordsBody").innerHTML =
    page.map((r) => "<tr>" + renderRecordCells(r, true) + "</tr>").join("") ||
    '<tr><td colspan="8" style="text-align:center;padding:45px">没有符合条件的商品记录，请调整筛选或发布新商品。</td></tr>';
  $("#pageSummary").textContent =
    `共 ${list.length} 条，第 ${state.page} / ${pages} 页`;
  $("#pageNumber").textContent = state.page;
  $("#prevPage").disabled = state.page <= 1;
  $("#nextPage").disabled = state.page >= pages;
  $$("#recordsBody [data-action]").forEach(
    (b) =>
      (b.onclick = () => {
        const r = state.records.find((x) => x.id === Number(b.dataset.id));
        if (!r) return;
        if (b.dataset.action === "view") showDetail(r);
        if (b.dataset.action === "edit") showForm(r);
        if (b.dataset.action === "delete") confirmDelete(r);
      }),
  );
}

function renderOrderSide() {
  const pending = state.orders.filter((o) => o.status === "待确认").length;
  $("#orderBadge").textContent = pending || state.orders.length;
  $("#dashOrders").innerHTML =
    state.orders
      .slice(0, 4)
      .map(
        (o) =>
          `<div class="mini-item"><div><b>${escapeHtml(o.title)}</b><small>${escapeHtml(o.order_no)} · 买家 ${escapeHtml(o.buyer_name)}</small></div><span class="pill">${formatCurrency(o.amount)}</span></div>`,
      )
      .join("") || '<div class="mini-item">暂无订单</div>';
  $("#dashLogs").innerHTML =
    state.logs
      .slice(0, 4)
      .map(
        (l) =>
          `<div class="mini-item"><div><span class="log-tag">[${escapeHtml(l.action)}]</span> ${escapeHtml(l.detail || l.target_code)}<small>${escapeHtml(l.created_at)} · ${escapeHtml(l.operator)}</small></div></div>`,
      )
      .join("") || '<div class="mini-item">暂无操作日志</div>';

  const sum = state.orders
    .filter((o) => o.status === "已完成")
    .reduce((s, o) => s + Number(o.amount || 0), 0);
  const oc = [
    ["▣", "订单总数", state.orders.length, "笔"],
    ["◷", "待确认订单", pending, "笔"],
    [
      "✓",
      "已完成订单",
      state.orders.filter((o) => o.status === "已完成").length,
      "笔",
    ],
    ["¥", "已完成成交额", Math.round(sum * 100) / 100, "元"],
  ];
  $("#orderMetrics").innerHTML = oc
    .map(
      (x) =>
        `<article class="metric"><span>${x[0]}</span><div><small>${x[1]}</small><strong>${x[2]}</strong></div><em>${x[3]}</em></article>`,
    )
    .join("");

  $("#ordersBody").innerHTML =
    state.orders
      .map((o) => {
        const cls =
          o.status === "已完成" ? "s2" : o.status === "待确认" ? "s0" : "s3";
        const ops =
          o.status === "待确认"
            ? `<button class="action-btn done" data-order-act="已完成" data-order-id="${o.id}">确认完成</button><button class="action-btn delete" data-order-act="已取消" data-order-id="${o.id}">取消</button>`
            : `<span style="color:#94a3b8;font-size:11px">已归档</span>`;
        return `<tr><td>${escapeHtml(o.order_no)}</td><td class="record-title">${escapeHtml(o.title)}</td><td>${escapeHtml(o.buyer_name)}</td><td>${escapeHtml(o.seller_name)}</td><td><span class="price">${formatCurrency(o.amount)}</span></td><td><span class="status ${cls}">${escapeHtml(o.status)}</span></td><td>${escapeHtml(o.order_date)}</td><td>${ops}</td></tr>`;
      })
      .join("") ||
    '<tr><td colspan="8" style="text-align:center;padding:40px">暂无订单，点击右上角“新建订单”发起交易。</td></tr>';

  $$("[data-order-act]").forEach(
    (b) =>
      (b.onclick = () =>
        updateOrderStatus(Number(b.dataset.orderId), b.dataset.orderAct)),
  );
}

function countByField(key) {
  const arr = key === "category" ? APP_CONFIG.categories : APP_CONFIG.statuses;
  return arr.map((k) => ({
    name: k,
    n: state.records.filter((r) => r[key] === k).length,
    value: state.records
      .filter((r) => r[key] === k)
      .reduce((s, r) => s + Number(r.value), 0),
  }));
}

function drawAxes(ctx, W, H, maxVal = 4) {
  ctx.strokeStyle = "#e8edf3";
  ctx.lineWidth = 1;
  ctx.fillStyle = "#8a97a8";
  ctx.font = "10px sans-serif";
  ctx.textAlign = "right";
  for (let i = 0; i <= 4; i++) {
    const y = 25 + ((H - 70) * i) / 4;
    ctx.beginPath();
    ctx.moveTo(42, y);
    ctx.lineTo(W - 18, y);
    ctx.stroke();
    ctx.fillText(String(Math.round((maxVal * (4 - i)) / 4)), 36, y + 3);
  }
}

function drawLine() {
  const c = $("#trendChart"),
    ctx = c.getContext("2d"),
    W = 700,
    H = 260;
  ctx.clearRect(0, 0, W, H);
  const map = {};
  state.records.forEach((r) => {
    map[r.date] = (map[r.date] || 0) + 1;
  });
  const dates = Object.keys(map).sort().slice(-8);
  const vals = dates.map((d) => map[d]);
  const maxV =
    vals.length && Math.max(...vals) <= 4
      ? 4
      : Math.ceil(Math.max(2, ...vals) / 4) * 4;
  drawAxes(ctx, W, H, maxV);
  if (!vals.length) {
    ctx.fillStyle = "#7c899d";
    ctx.font = "12px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("暂无发布趋势数据", W / 2, H / 2);
    return;
  }
  const pts = vals.map((v, i) => ({
    x: vals.length === 1 ? W / 2 : 60 + (i * (W - 110)) / (vals.length - 1),
    y: H - 40 - (v / maxV) * (H - 70),
  }));
  ctx.beginPath();
  pts.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
  ctx.strokeStyle = APP_CONFIG.color;
  ctx.lineWidth = 3;
  ctx.lineJoin = "round";
  ctx.stroke();
  ctx.lineTo(pts[pts.length - 1].x, H - 40);
  ctx.lineTo(pts[0].x, H - 40);
  ctx.closePath();
  const grad = ctx.createLinearGradient(0, 20, 0, H - 40);
  grad.addColorStop(0, "rgba(15,116,184,0.20)");
  grad.addColorStop(1, "rgba(15,116,184,0.01)");
  ctx.fillStyle = grad;
  ctx.fill();
  pts.forEach((p, i) => {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, 7);
    ctx.fillStyle = APP_CONFIG.color;
    ctx.fill();
    ctx.beginPath();
    ctx.arc(p.x, p.y, 2.5, 0, 7);
    ctx.fillStyle = "#fff";
    ctx.fill();
    ctx.fillStyle = APP_CONFIG.color;
    ctx.font = "bold 11px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(vals[i] + "件", p.x, p.y - 11);
    ctx.fillStyle = "#7b889b";
    ctx.font = "10px sans-serif";
    ctx.fillText(dates[i].slice(5), p.x, H - 15);
  });
}

function drawDonut() {
  const c = $("#donutChart"),
    ctx = c.getContext("2d"),
    data = countByField("category");
  const total = state.records.length,
    sum = Math.max(1, total);
  let start = -Math.PI / 2;
  ctx.clearRect(0, 0, 240, 210);
  data.forEach((d, i) => {
    if (!d.n) return;
    const end = start + (d.n / sum) * Math.PI * 2 - 0.025;
    ctx.beginPath();
    ctx.arc(105, 105, 74, start, Math.max(start, end));
    ctx.arc(105, 105, 47, Math.max(start, end), start, true);
    ctx.closePath();
    ctx.fillStyle = palette[i % palette.length];
    ctx.fill();
    start += (d.n / sum) * Math.PI * 2;
  });
  ctx.fillStyle = APP_CONFIG.color;
  ctx.font = "bold 24px sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(total, 105, 108);
  ctx.fillStyle = "#7b889b";
  ctx.font = "11px sans-serif";
  ctx.fillText("商品总数", 105, 126);
  $("#legend").innerHTML = data
    .map(
      (d, i) =>
        `<div class="legend-item"><i style="background:${palette[i]}"></i><span>${d.name}</span><b>${d.n}</b></div>`,
    )
    .join("");
}

function drawBars(canvas, data, colorBy = false, colors = palette) {
  const ctx = canvas.getContext("2d"),
    W = 650,
    H = 310,
    rawMax = Math.max(1, ...data.map((d) => d.n)),
    max = rawMax <= 4 ? 4 : Math.ceil(rawMax / 4) * 4;
  ctx.clearRect(0, 0, W, H);
  drawAxes(ctx, W, H, max);
  const bw = ((W - 110) / data.length) * 0.46;
  data.forEach((d, i) => {
    const x = 65 + (i * (W - 100)) / data.length,
      h = (d.n / max) * (H - 95),
      y = H - 40 - h;
    ctx.fillStyle = colorBy ? colors[i % colors.length] : APP_CONFIG.color;
    ctx.beginPath();
    ctx.roundRect(x, y, bw, Math.max(h, d.n ? 3 : 0), 5);
    ctx.fill();
    ctx.fillStyle = "#6e7d91";
    ctx.font = "12px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(d.name, x + bw / 2, H - 16);
    ctx.fillStyle = APP_CONFIG.color;
    ctx.font = "bold 12px sans-serif";
    ctx.fillText(d.n, x + bw / 2, y - 8);
  });
}

function renderAnalytics() {
  drawBars($("#barChart"), countByField("category"));
  drawBars($("#statusChart"), countByField("status"), true, statusColors);
  const cats = countByField("category"),
    best = cats.slice().sort((a, b) => b.n - a.n)[0] || { name: "-", n: 0 };
  const s = computeStats(),
    avg = s.total ? Math.round((s.value / s.total) * 10) / 10 : 0;
  const turnover = state.orders
    .filter((o) => o.status === "已完成")
    .reduce((sum, o) => sum + Number(o.amount || 0), 0);
  $("#insights").innerHTML = [
    [
      "平均挂牌价格",
      formatCurrency(avg),
      `当前 ${s.total} 件商品平均挂牌价，折扣力度显著。`,
    ],
    [
      "最活跃分类",
      best.name,
      `该分类共有 ${best.n} 件挂牌商品，可结合筛选进一步查看。`,
    ],
    [
      "已完成成交额",
      formatCurrency(Math.round(turnover * 100) / 100),
      `累计 ${state.orders.filter((o) => o.status === "已完成").length} 笔已完成订单成交金额合计。`,
    ],
  ]
    .map(
      (x) =>
        `<article class="card insight"><small>${x[0]}</small><strong>${x[1]}</strong><p>${x[2]}</p></article>`,
    )
    .join("");
}

function renderAll() {
  renderMetrics();
  renderRecent();
  renderRecords();
  drawLine();
  drawDonut();
  renderOrderSide();
  renderAnalytics();
  updateMode();
}

function showView(name) {
  $$(".view").forEach((v) =>
    v.classList.toggle("active", v.id === "view-" + name),
  );
  $$(".nav[data-view]").forEach((b) =>
    b.classList.toggle("active", b.dataset.view === name),
  );
  const titles = {
    dashboard: "系统工作台",
    records: "商品数据管理",
    orders: "交易订单管理",
    analytics: "统计分析",
    settings: "系统设置",
  };
  $("#pageTitle").textContent = "校园二手交易平台 · " + (titles[name] || "");
  if (name === "analytics") renderAnalytics();
  if (name === "dashboard") {
    drawLine();
    drawDonut();
  }
  window.scrollTo(0, 0);
}

function showModal(title, body, onOk = null, okText = "确定") {
  $("#modalTitle").textContent = title;
  $("#modalBody").innerHTML = body;
  $("#modalOk").textContent = okText;
  $("#modalOk").onclick = onOk || closeModal;
  $("#modal").classList.add("visible");
}
function closeModal() {
  $("#modal").classList.remove("visible");
}

function showForm(r = null) {
  const a = r || {
    title: "",
    person: "",
    category: APP_CONFIG.categories[0],
    status: APP_CONFIG.statuses[1] || APP_CONFIG.statuses[0],
    date: new Date().toISOString().slice(0, 10),
    value: "",
    note: "",
    condition_level: "九成新",
    original_price: "",
    location: "校内当面交易",
    contact: "",
  };
  const field = (key, type = "text", extra = "") =>
    `<label class="form-field">${APP_CONFIG.labels[key] || key}<input id="f-${key}" type="${type}" value="${escapeHtml(a[key])}" ${extra}></label>`;
  showModal(
    r ? "编辑商品信息" : "发布闲置物品",
    `<div class="form-grid">
      ${field("title", "text", 'placeholder="例如：九成新自行车"')}${field("person", "text", 'placeholder="卖家姓名"')}
      <label class="form-field">物品分类<select id="f-category">${APP_CONFIG.categories.map((x) => `<option ${x === a.category ? "selected" : ""}>${x}</option>`).join("")}</select></label>
      <label class="form-field">交易状态<select id="f-status">${APP_CONFIG.statuses.map((x) => `<option ${x === a.status ? "selected" : ""}>${x}</option>`).join("")}</select></label>
      ${field("value", "number", 'min="0" step="0.01"')}${field("original_price", "number", 'min="0" step="0.01"')}
      <label class="form-field">物品成色<select id="f-condition_level">${APP_CONFIG.conditions.map((x) => `<option ${x === a.condition_level ? "selected" : ""}>${x}</option>`).join("")}</select></label>
      ${field("date", "date")}
      <label class="form-field">交易地点<input id="f-location" value="${escapeHtml(a.location)}"></label>
      <label class="form-field">联系方式<input id="f-contact" value="${escapeHtml(a.contact)}" placeholder="手机号或微信号"></label>
      <label class="form-field full">商品详情描述<textarea id="f-note" placeholder="描述商品使用情况、配件、交易说明等">${escapeHtml(a.note)}</textarea></label>
    </div>`,
    () => saveRecord(r),
    r ? "保存修改" : "确认发布",
  );
}

async function saveRecord(original) {
  if (state.busy) return;
  const r = {
    title: $("#f-title").value.trim(),
    person: $("#f-person").value.trim(),
    category: $("#f-category").value,
    status: $("#f-status").value,
    date: $("#f-date").value,
    value: Number($("#f-value").value),
    original_price: Number($("#f-original_price").value || 0),
    condition_level: $("#f-condition_level").value,
    location: $("#f-location").value.trim() || "校内当面交易",
    contact: $("#f-contact").value.trim(),
    note: $("#f-note").value.trim(),
  };
  if (
    !r.title ||
    !r.person ||
    !r.date ||
    !Number.isFinite(r.value) ||
    r.value < 0 ||
    r.original_price < 0
  ) {
    toast("请完整填写必填项，价格与原价不能小于 0");
    return;
  }
  state.busy = true;
  try {
    if (state.online) {
      const url = "/api/records" + (original ? "/" + original.id : "");
      const res = await fetch(url, {
        method: original ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(r),
      });
      const data = await res.json();
      if (!res.ok) throw Error(data.error);
      if (original) Object.assign(original, data.record);
      else state.records.unshift(data.record);
      await loadLogs();
    } else if (original) Object.assign(original, r);
    else {
      const id = Math.max(0, ...state.records.map((x) => x.id)) + 1;
      state.records.unshift({
        ...r,
        id,
        code: APP_CONFIG.id + "-" + (1000 + id),
        views: 0,
      });
    }
    cacheState();
    closeModal();
    renderAll();
    toast(original ? "商品修改已保存" : "闲置商品发布成功");
  } catch (e) {
    toast("保存失败：" + e.message);
  }
  state.busy = false;
}

async function loadLogs() {
  try {
    const r = await fetch("/api/logs");
    if (r.ok) state.logs = (await r.json()).logs;
  } catch (_) {}
}

function showDetail(r) {
  const items = [
    ["商品编号", r.code],
    ["物品名称", r.title],
    ["发布同学", r.person],
    ["物品分类", r.category],
    ["交易状态", r.status],
    ["物品成色", r.condition_level || "九成新"],
    ["物品价格", formatCurrency(r.value)],
    [
      "原价参考",
      r.original_price ? formatCurrency(r.original_price) : "未填写",
    ],
    ["发布日期", r.date],
    ["交易地点", r.location || "-"],
    ["联系方式", r.contact || "-"],
    ["浏览次数", (r.views || 0) + " 次"],
  ];
  showModal(
    "商品详情",
    `<div class="detail-grid">${items.map((x, i) => `<div class="detail-item"><small>${x[0]}</small><b id="${i === 11 ? "detailViews" : ""}">${escapeHtml(x[1])}</b></div>`).join("")}</div><div class="note-box"><b>商品描述：</b>${escapeHtml(r.note || "暂无补充说明")}</div>`,
  );
  if (state.online) {
    fetch(`/api/records/${r.id}/view`, { method: "POST" })
      .then((res) => res.json())
      .then((d) => {
        if (d.record) {
          r.views = d.record.views;
          const el = $("#detailViews");
          if (el) el.textContent = r.views + " 次";
        }
      })
      .catch(() => {});
  }
}

function confirmDelete(r) {
  showModal(
    "确认删除",
    `<p>确定删除商品“${escapeHtml(r.title)}”吗？删除后关联的订单与收藏记录将由外键级联清理。</p>`,
    async () => {
      try {
        if (state.online) {
          const res = await fetch("/api/records/" + r.id, { method: "DELETE" });
          if (!res.ok) throw Error("后端删除失败");
          await loadLogs();
        }
        state.records = state.records.filter((x) => x.id !== r.id);
        cacheState();
        closeModal();
        renderAll();
        toast("商品记录已删除");
      } catch (e) {
        toast(e.message);
      }
    },
    "确认删除",
  );
}

function showOrderForm() {
  const avail = state.records.filter((r) => r.status === "出售中");
  if (!avail.length) {
    toast("当前没有“出售中”状态的商品，请先在商品管理中上架");
    return;
  }
  showModal(
    "新建交易订单",
    `<div class="form-grid">
    <label class="form-field full">选择出售中商品<select id="o-record">${avail.map((r) => `<option value="${r.id}">${escapeHtml(r.title)}（${formatCurrency(r.value)} · ${escapeHtml(r.person)}）</option>`).join("")}</select></label>
    <label class="form-field">买家姓名<input id="o-buyer" placeholder="请输入购买同学姓名"></label>
    <label class="form-field">下单日期<input id="o-date" type="date" value="${new Date().toISOString().slice(0, 10)}"></label>
    <label class="form-field full">交易备注<textarea id="o-note" placeholder="约定交易时间、地点等"></textarea></label>
  </div><p style="font-size:11px">提示：订单创建后为“待确认”，点击“确认完成”将触发数据库触发器自动把商品状态改为“已售出”。</p>`,
    submitOrder,
    "创建订单",
  );
}

async function submitOrder() {
  const body = {
    record_id: Number($("#o-record").value),
    buyer_name: $("#o-buyer").value.trim(),
    order_date: $("#o-date").value,
    note: $("#o-note").value.trim(),
  };
  if (!body.buyer_name) {
    toast("请填写买家姓名");
    return;
  }
  try {
    if (state.online) {
      const res = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) throw Error(data.error);
    } else {
      const g = state.records.find((x) => x.id === body.record_id);
      state.orders.unshift({
        id: Math.max(0, ...state.orders.map((o) => o.id)) + 1,
        order_no:
          "DD" +
          body.order_date.replaceAll("-", "") +
          String(Date.now()).slice(-4),
        record_id: g.id,
        title: g.title,
        buyer_name: body.buyer_name,
        seller_name: g.person,
        amount: g.value,
        status: "待确认",
        order_date: body.order_date,
        note: body.note,
      });
    }
    await refreshOrdersAndGoods();
    closeModal();
    toast("交易订单创建成功");
  } catch (e) {
    toast("创建订单失败：" + e.message);
  }
}

async function updateOrderStatus(id, status) {
  try {
    if (state.online) {
      const res = await fetch("/api/orders/" + id, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      const data = await res.json();
      if (!res.ok) throw Error(data.error);
    } else {
      const o = state.orders.find((x) => x.id === id);
      if (o) {
        o.status = status;
        if (status === "已完成") {
          const g = state.records.find((x) => x.id === o.record_id);
          if (g) g.status = "已售出";
        }
      }
    }
    await refreshOrdersAndGoods();
    toast(
      status === "已完成" ? "交易已完成，商品状态已同步为已售出" : "订单已取消",
    );
  } catch (e) {
    toast("操作失败：" + e.message);
  }
}

async function refreshOrdersAndGoods() {
  if (state.online) {
    const [rRes, oRes] = await Promise.all([
      fetch("/api/records"),
      fetch("/api/orders"),
    ]);
    state.records = (await rRes.json()).records;
    state.orders = (await oRes.json()).orders;
    await loadLogs();
  }
  cacheState();
  renderAll();
}

function downloadFile(name, content, type = "text/plain") {
  const a = document.createElement("a"),
    b = new Blob([content], { type: type + ";charset=utf-8" });
  a.href = URL.createObjectURL(b);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

function exportCSV() {
  const keys = ["title", "person", "category", "status", "date", "value"];
  const rows = [
    [
      "编号",
      ...keys.map((k) => APP_CONFIG.labels[k]),
      "物品成色",
      "交易地点",
      "备注",
    ],
    ...getFilteredRecords().map((r) => [
      r.code,
      ...keys.map((k) => r[k]),
      r.condition_level || "",
      r.location || "",
      r.note,
    ]),
  ];
  downloadFile(
    APP_CONFIG.slug + ".csv",
    "﻿" +
      rows
        .map((r) =>
          r
            .map((x) => '"' + String(x ?? "").replaceAll('"', '""') + '"')
            .join(","),
        )
        .join("\n"),
    "text/csv",
  );
  toast(`已导出 ${getFilteredRecords().length} 条记录`);
}

function resetFilters() {
  state.search = "";
  state.category = state.status = "all";
  state.page = 1;
  $("#searchInput").value = "";
  $("#globalSearch").value = "";
  $("#categoryFilter").value = "all";
  $("#statusFilter").value = "all";
  renderRecords();
}

function init() {
  document.documentElement.style.setProperty(
    "--accent",
    APP_CONFIG.color || "#0f74b8",
  );
  APP_CONFIG.categories.forEach((x) =>
    $("#categoryFilter").insertAdjacentHTML(
      "beforeend",
      `<option>${x}</option>`,
    ),
  );
  APP_CONFIG.statuses.forEach((x) =>
    $("#statusFilter").insertAdjacentHTML("beforeend", `<option>${x}</option>`),
  );
  $("#portText").textContent = 8200 + Number(APP_CONFIG.id);

  $$(".nav[data-view]").forEach(
    (b) => (b.onclick = () => showView(b.dataset.view)),
  );
  ["#addMain", "#addRecord", "#welcomeAdd"].forEach(
    (s) => ($(s).onclick = () => showForm()),
  );
  $("#viewAll").onclick = () => showView("records");
  $("#viewOrders").onclick = () => showView("orders");
  $("#addOrder").onclick = showOrderForm;
  $("#exportBtn").onclick =
    $("#exportTop").onclick =
    $("#analyticsExport").onclick =
      exportCSV;

  $("#searchInput").oninput = (e) => {
    state.search = e.target.value;
    state.page = 1;
    renderRecords();
  };
  $("#globalSearch").oninput = (e) => {
    state.search = e.target.value;
    state.page = 1;
    $("#searchInput").value = e.target.value;
    showView("records");
    renderRecords();
  };
  $("#categoryFilter").onchange = (e) => {
    state.category = e.target.value;
    state.page = 1;
    renderRecords();
  };
  $("#statusFilter").onchange = (e) => {
    state.status = e.target.value;
    state.page = 1;
    renderRecords();
  };
  $("#resetFilters").onclick = resetFilters;
  $("#prevPage").onclick = () => {
    state.page--;
    renderRecords();
  };
  $("#nextPage").onclick = () => {
    state.page++;
    renderRecords();
  };

  $("#modalClose").onclick = closeModal;
  $("#modal").onclick = (e) => {
    if (e.target.id === "modal") closeModal();
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });

  $("#guideBtn").onclick = () =>
    showModal(
      "平台使用指南",
      `<ol><li>工作台展示商品总数、出售中数量、已售出数量、发布趋势、分类占比及最新订单与日志。</li><li>商品管理支持发布闲置、编辑成色与价格、审核上架、搜索筛选、分页与导出 CSV。</li><li>交易订单中可为“出售中”商品创建订单，确认完成后系统自动联动商品状态。</li><li>统计分析展示分类分布、状态结构、均价与成交额指标。</li><li>设置页支持 JSON 备份/导入、后端连接检查与启停脚本说明。</li></ol><p>推荐使用启动脚本运行完整后端：</p><pre>./start.sh        # 启动（Windows 双击 start.bat）\n# 浏览器访问 http://127.0.0.1:${8200 + Number(APP_CONFIG.id)}\n./stop.sh         # 停止（Windows 双击 stop.bat）</pre>`,
    );

  $("#backupBtn").onclick = () => {
    downloadFile(
      APP_CONFIG.slug + "-backup.json",
      JSON.stringify(state.records, null, 2),
      "application/json",
    );
    toast("JSON 备份已导出");
  };
  $("#importInput").onchange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      if (!Array.isArray(data) || !data.every((x) => x.title && x.person))
        throw Error("JSON 必须是包含 title 和 person 的记录数组");
      if (state.online) {
        for (const r of data) {
          const copy = { ...r };
          delete copy.id;
          delete copy.code;
          await fetch("/api/records", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(copy),
          });
        }
        await loadRecords();
      } else {
        state.records = data.map((r, i) => ({
          ...r,
          id: i + 1,
          code: r.code || APP_CONFIG.id + "-" + (1001 + i),
        }));
        cacheState();
        renderAll();
      }
      toast(`已导入 ${data.length} 条记录`);
    } catch (err) {
      toast("导入失败：" + err.message);
    }
    e.target.value = "";
  };

  $("#resetData").onclick = () => {
    if (state.online) {
      toast("SQLite 后端模式请通过商品管理维护数据");
      return;
    }
    showModal(
      "重置演示数据",
      "<p>将清除当前浏览器修改并恢复工程内置示例，是否继续？</p>",
      () => {
        state.records = createSeedRecords();
        cacheState();
        closeModal();
        renderAll();
        toast("已恢复初始演示数据");
      },
      "确认重置",
    );
  };

  $("#checkServer").onclick = async () => {
    await loadRecords();
    toast(
      state.online
        ? "SQLite 后端连接成功（6 张数据表就绪）"
        : "未检测到后端，继续使用浏览器模式",
    );
  };
  window.__course = {
    state,
    C: APP_CONFIG,
    renderAll,
    showView,
    showForm,
    closeModal,
    exportCSV,
    resetFilters,
  };
  loadRecords().then(() => {
    window.__ready = true;
  });
}

init();

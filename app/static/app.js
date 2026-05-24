const examples = {
  ready: {
    title: "בדיקת מצב מערכת",
    description: "בדיקת readiness ו-research-only safeguards.",
    method: "GET",
    endpoint: "/v1/ready",
    payload: null,
  },
  method: {
    title: "בחירת שיטה סטטיסטית",
    description: "בחירת שיטת מחקר לפי סוג משתנה, קבוצות והנחות.",
    method: "POST",
    endpoint: "/v1/select_statistical_method",
    payload: {
      research_question: "האם תשואת המניה שונה בין שתי תקופות?",
      outcome_type: "continuous",
      groups: 2,
      paired: false,
      normality_assumed: true,
      sample_size: 80,
    },
  },
  dataset: {
    title: "תיאור Dataset",
    description: "סיווג משתנים, missing values וסטטיסטיקה תיאורית.",
    method: "POST",
    endpoint: "/v1/describe_dataset",
    payload: {
      rows: [
        { close: 100.0, volume: 1200, sector: "technology" },
        { close: 101.5, volume: 1320, sector: "technology" },
        { close: 99.8, volume: 980, sector: "finance" },
        { close: null, volume: 1100, sector: "finance" },
      ],
    },
  },
  ohlcv: {
    title: "ניתוח OHLCV",
    description: "בדיקת איכות נתוני מחיר/נפח, תשואות ומדדי סיכון.",
    method: "POST",
    endpoint: "/v1/analyze_ohlcv",
    payload: {
      ticker: "TEST",
      rows: Array.from({ length: 36 }, (_, index) => {
        const day = String((index % 28) + 1).padStart(2, "0");
        const price = 100 + index * 0.8;
        return {
          date: `2025-01-${day}`,
          open: Number(price.toFixed(2)),
          high: Number((price + 1.2).toFixed(2)),
          low: Number((price - 1.1).toFixed(2)),
          close: Number((price + 0.4).toFixed(2)),
          volume: 1000 + index * 25,
          as_of: "2025-02-15",
          is_corporate_action_adjusted: true,
        };
      }),
    },
  },
  event: {
    title: "Event Study",
    description: "ניתוח חלון אירוע, תשואה חריגה ונפח חריג.",
    method: "POST",
    endpoint: "/v1/event_study",
    payload: {
      ticker: "TEST",
      event_date: "2025-01-15",
      pre_window: 5,
      post_window: 5,
      rows: Array.from({ length: 28 }, (_, index) => {
        const day = String(index + 1).padStart(2, "0");
        const eventJump = index === 14 ? 4 : 0;
        const price = 100 + index * 0.4 + eventJump;
        return {
          date: `2025-01-${day}`,
          open: Number(price.toFixed(2)),
          high: Number((price + 1).toFixed(2)),
          low: Number((price - 1).toFixed(2)),
          close: Number((price + 0.3).toFixed(2)),
          volume: index === 14 ? 2800 : 1200 + index * 10,
          as_of: "2025-02-15",
          is_corporate_action_adjusted: true,
        };
      }),
    },
  },
  portfolio: {
    title: "ניתוח פורטפוליו",
    description: "ריכוזיות, משקל פוזיציות וחשיפה לפי סקטור.",
    method: "POST",
    endpoint: "/v1/analyze_portfolio",
    payload: {
      base_currency: "USD",
      positions: [
        { ticker: "AAPL", quantity: 10, market_value: 1900, sector: "technology" },
        { ticker: "MSFT", quantity: 8, market_value: 2500, sector: "technology" },
        { ticker: "JNJ", quantity: 6, market_value: 900, sector: "healthcare" },
      ],
    },
  },
  signal: {
    title: "Score Signal",
    description: "ציון מחקרי מותנה לפי evidence, robustness, risk ו-actionability.",
    method: "POST",
    endpoint: "/v1/score_signal",
    payload: {
      evidence: 82,
      robustness: 74,
      risk: 35,
      actionability: 70,
      data_gaps: [],
      no_go_flags: [],
    },
  },
};

let activePanel = "ready";

const tabs = document.querySelectorAll(".tab");
const title = document.getElementById("panel-title");
const description = document.getElementById("panel-description");
const payload = document.getElementById("payload");
const runBtn = document.getElementById("run-btn");
const resetBtn = document.getElementById("reset-btn");
const resultTitle = document.getElementById("result-title");
const resultCode = document.getElementById("result-code");
const summary = document.getElementById("summary");
const rawJson = document.getElementById("raw-json");
const apiKey = document.getElementById("api-key");
const statusStrip = document.getElementById("status-strip");
const systemStatus = document.getElementById("system-status");

function pretty(value) {
  if (value === null) {
    return "";
  }
  return JSON.stringify(value, null, 2);
}

function setPanel(panelName) {
  activePanel = panelName;
  const panel = examples[panelName];
  title.textContent = panel.title;
  description.textContent = panel.description;
  payload.value = pretty(panel.payload);
  payload.disabled = panel.method === "GET";
  tabs.forEach((tab) => tab.classList.toggle("active", tab.dataset.panel === panelName));
  setIdle();
}

function setIdle() {
  resultTitle.textContent = "ממתין להרצה";
  resultCode.textContent = "idle";
  resultCode.className = "badge";
  summary.innerHTML = "";
  rawJson.textContent = "{}";
}

function headers() {
  const output = { "Content-Type": "application/json" };
  const key = apiKey.value.trim();
  if (key) {
    output["X-API-Key"] = key;
  }
  return output;
}

async function request(panel) {
  const options = { method: panel.method, headers: headers() };
  if (panel.method !== "GET") {
    try {
      options.body = JSON.stringify(JSON.parse(payload.value));
    } catch (error) {
      throw new Error(`JSON לא תקין: ${error.message}`);
    }
  }

  const response = await fetch(panel.endpoint, options);
  const text = await response.text();
  let body = {};
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = { detail: text };
    }
  }
  if (!response.ok) {
    const detail = Array.isArray(body.detail) ? "שגיאת ולידציה בקלט" : body.detail || response.statusText;
    throw new Error(`${response.status}: ${detail}`);
  }
  return { status: response.status, body };
}

function addBlock(heading, content) {
  if (content === undefined || content === null || content === "" || (Array.isArray(content) && content.length === 0)) {
    return;
  }
  const block = document.createElement("section");
  block.className = "summary-block";
  const h3 = document.createElement("h3");
  h3.textContent = heading;
  block.appendChild(h3);

  if (Array.isArray(content)) {
    const ul = document.createElement("ul");
    content.forEach((item) => {
      const li = document.createElement("li");
      li.textContent = String(item);
      ul.appendChild(li);
    });
    block.appendChild(ul);
  } else if (typeof content === "object") {
    Object.entries(content).slice(0, 12).forEach(([key, value]) => {
      const row = document.createElement("div");
      row.className = "kv";
      const k = document.createElement("span");
      k.textContent = key;
      const v = document.createElement("span");
      v.textContent = typeof value === "object" ? JSON.stringify(value) : String(value);
      row.append(k, v);
      block.appendChild(row);
    });
  } else {
    const p = document.createElement("p");
    p.textContent = String(content);
    block.appendChild(p);
  }

  summary.appendChild(block);
}

function renderSummary(body) {
  summary.innerHTML = "";
  addBlock("מצב", {
    status: body.status || "ok",
    decision: body.decision || "n/a",
    research_only: body.research_only,
    analysis_id: body.analysis_id || "n/a",
  });
  addBlock("פירוש", body.interpretation);
  addBlock("אזהרות", body.warnings);
  addBlock("פערי מידע", body.data_gaps);
  addBlock("מגבלות", body.limitations);
  addBlock("ראיות", body.evidence);
  addBlock("סיכון", body.risk);
  addBlock("פעולה", body.actionability);
  addBlock("משתנים", body.variables);
  addBlock("מודל", body.model_card);
}

async function runActivePanel() {
  const panel = examples[activePanel];
  resultTitle.textContent = "מריץ...";
  resultCode.textContent = "wait";
  resultCode.className = "badge";
  summary.innerHTML = "";

  try {
    const { status, body } = await request(panel);
    resultTitle.textContent = "הניתוח הושלם";
    resultCode.textContent = String(status);
    resultCode.className = "badge ok";
    renderSummary(body);
    rawJson.textContent = JSON.stringify(body, null, 2);
  } catch (error) {
    resultTitle.textContent = "ההרצה נכשלה";
    resultCode.textContent = "error";
    resultCode.className = "badge error";
    addBlock("שגיאה", error.message);
    rawJson.textContent = JSON.stringify({ error: error.message }, null, 2);
  }
}

async function checkSystemStatus() {
  try {
    const response = await fetch("/v1/ready");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    statusStrip.className = "status-strip ok";
    systemStatus.textContent = "המערכת זמינה ומוגדרת כ-research-only";
  } catch (error) {
    statusStrip.className = "status-strip error";
    systemStatus.textContent = `בדיקת זמינות נכשלה: ${error.message}`;
  }
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => setPanel(tab.dataset.panel));
});

runBtn.addEventListener("click", runActivePanel);
resetBtn.addEventListener("click", () => setPanel(activePanel));

setPanel(activePanel);
checkSystemStatus();

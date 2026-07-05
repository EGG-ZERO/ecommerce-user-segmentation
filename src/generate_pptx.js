const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

// ============================================================
// Color palette: Ocean Gradient
// ============================================================
const C = {
  navy: "1E2761",
  deepBlue: "065A82",
  teal: "1C7293",
  ice: "CADCFC",
  white: "FFFFFF",
  offWhite: "F5F7FA",
  lightGray: "E8ECF1",
  midGray: "8896A6",
  darkText: "1E293B",
  bodyText: "475569",
  accent: "0891B2",
  green: "059669",
  red: "DC2626",
  orange: "D97706",
  purple: "7C3AED",
};

const BASE = path.resolve(__dirname, "..");
const OUTPUT = path.join(BASE, "output");
const IMG = (name) => path.join(OUTPUT, name);

// ============================================================
// Helper: render react-icon to base64 PNG
// ============================================================
function renderIconSvg(IconComponent, color, size) {
  return ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
}

async function iconToBase64Png(IconComponent, color, size = 256) {
  const svg = renderIconSvg(IconComponent, color, size);
  const pngBuffer = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + pngBuffer.toString("base64");
}

// ============================================================
// Helper: shadow factory (avoid object reuse corruption)
// ============================================================
const cardShadow = () => ({
  type: "outer", color: "000000", blur: 8, offset: 2, angle: 135, opacity: 0.1,
});

// ============================================================
// Main
// ============================================================
async function main() {
  const {
    FaUsers, FaShoppingCart, FaChartLine, FaChartPie,
    FaBullseye, FaCrown, FaHeart, FaStar, FaUserPlus,
    FaMoon, FaExclamationTriangle, FaUserSlash, FaEllipsisH,
    FaDatabase, FaRobot, FaMoneyBillWave, FaArrowRight,
    FaCheckCircle, FaLightbulb,
  } = require("react-icons/fa");

  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.author = "Data Analyst";
  pres.title = "电商用户分层与复购预测分析报告";

  // Preload icons
  const icons = {};
  const iconList = [
    ["users", FaUsers, C.white],
    ["cart", FaShoppingCart, C.white],
    ["chartLine", FaChartLine, C.white],
    ["chartPie", FaChartPie, C.white],
    ["bullseye", FaBullseye, C.white],
    ["crown", FaCrown, C.white],
    ["heart", FaHeart, C.white],
    ["star", FaStar, C.white],
    ["userPlus", FaUserPlus, C.white],
    ["moon", FaMoon, C.white],
    ["warning", FaExclamationTriangle, C.white],
    ["userSlash", FaUserSlash, C.white],
    ["ellipsis", FaEllipsisH, C.white],
    ["database", FaDatabase, C.white],
    ["robot", FaRobot, C.white],
    ["money", FaMoneyBillWave, C.white],
    ["arrow", FaArrowRight, C.white],
    ["check", FaCheckCircle, C.white],
    ["lightbulb", FaLightbulb, C.white],
    ["usersAccent", FaUsers, "#" + C.accent],
    ["cartAccent", FaShoppingCart, "#" + C.accent],
    ["chartAccent", FaChartLine, "#" + C.accent],
    ["dbAccent", FaDatabase, "#" + C.accent],
    ["robotAccent", FaRobot, "#" + C.accent],
    ["moneyAccent", FaMoneyBillWave, "#" + C.accent],
  ];
  for (const [key, Comp, color] of iconList) {
    icons[key] = await iconToBase64Png(Comp, color);
  }

  // ========================================
  // SLIDE 1: Cover
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.navy };
    // Decorative bar
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.6, w: 10, h: 1.025, fill: { color: C.deepBlue },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.5, w: 10, h: 0.06, fill: { color: C.accent },
    });
    // Title
    s.addText("电商用户分层\n与复购预测分析报告", {
      x: 0.8, y: 1.0, w: 8.4, h: 2.4,
      fontSize: 38, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, lineSpacingMultiple: 1.3, margin: 0,
    });
    // Subtitle
    s.addText("基于RFM模型的客户价值分析与精准运营策略", {
      x: 0.8, y: 3.3, w: 8, h: 0.5,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.ice, margin: 0,
    });
    // Footer info
    s.addText("数据分析项目作品集", {
      x: 0.8, y: 4.75, w: 4, h: 0.4,
      fontSize: 12, fontFace: "Microsoft YaHei", color: C.ice, margin: 0,
    });
    s.addText("2024年度电商交易数据", {
      x: 5.2, y: 4.75, w: 4, h: 0.4,
      fontSize: 12, fontFace: "Microsoft YaHei", color: C.ice,
      align: "right", margin: 0,
    });
  }

  // ========================================
  // SLIDE 2: Project Background
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    // Title bar
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("项目背景与目标", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Background section
    s.addText("业务背景", {
      x: 0.8, y: 1.2, w: 4, h: 0.4,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });
    s.addText([
      { text: "电商平台积累了大量交易数据，但缺乏系统的客户分层体系。", options: { breakLine: true, fontSize: 13, color: C.bodyText } },
      { text: "不同价值的客户混在一起做运营，高价值客户没有专属服务，", options: { breakLine: true, fontSize: 13, color: C.bodyText } },
      { text: "流失风险客户缺少预警机制，促销资源撒胡椒面式浪费。", options: { fontSize: 13, color: C.bodyText } },
    ], { x: 0.8, y: 1.65, w: 4.2, h: 1.2, fontFace: "Microsoft YaHei", margin: 0 });

    // Goals section
    s.addText("分析目标", {
      x: 0.8, y: 3.0, w: 4, h: 0.4,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });

    const goals = [
      ["用RFM模型将客户分成可运营的群体", C.accent],
      ["为每个群体制定差异化运营策略", C.green],
      ["建立复购预测模型，量化精准营销ROI", C.purple],
    ];
    goals.forEach(([text, color], i) => {
      const y = 3.5 + i * 0.55;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.8, y, w: 0.06, h: 0.35, fill: { color },
      });
      s.addText(text, {
        x: 1.05, y, w: 4, h: 0.35,
        fontSize: 13, fontFace: "Microsoft YaHei", color: C.darkText, margin: 0,
        valign: "middle",
      });
    });

    // Right side: key metrics cards
    const metrics = [
      { icon: "usersAccent", label: "客户规模", value: "4,844", unit: "人" },
      { icon: "cartAccent", label: "交易记录", value: "22,142", unit: "条" },
      { icon: "chartAccent", label: "时间跨度", value: "12", unit: "个月" },
      { icon: "dbAccent", label: "客户特征", value: "15", unit: "个维度" },
    ];
    metrics.forEach((m, i) => {
      const col = i % 2;
      const row = Math.floor(i / 2);
      const x = 5.6 + col * 2.1;
      const y = 1.2 + row * 1.8;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 1.9, h: 1.5, fill: { color: C.white },
        shadow: cardShadow(),
      });
      s.addImage({ data: icons[m.icon], x: x + 0.65, y: y + 0.15, w: 0.5, h: 0.5 });
      s.addText(m.value, {
        x, y: y + 0.7, w: 1.9, h: 0.4,
        fontSize: 22, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, align: "center", margin: 0,
      });
      s.addText(m.label, {
        x, y: y + 1.1, w: 1.9, h: 0.3,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.midGray,
        align: "center", margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 3: Data Overview
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("数据概览与质量", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Data quality pipeline
    s.addText("数据清洗流程", {
      x: 0.8, y: 1.15, w: 4, h: 0.4,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });

    const pipeline = [
      { step: "原始数据", desc: "22,142条交易记录", color: C.deepBlue },
      { step: "去除缺失值", desc: "~3%缺失率", color: C.teal },
      { step: "去除退货", desc: "~5%退货率", color: C.accent },
      { step: "清洗后", desc: "保留95%+记录", color: C.green },
    ];
    pipeline.forEach((p, i) => {
      const x = 0.8 + i * 2.25;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.7, w: 1.9, h: 1.0, fill: { color: p.color },
      });
      s.addText(p.step, {
        x, y: 1.75, w: 1.9, h: 0.4,
        fontSize: 13, fontFace: "Microsoft YaHei", color: C.white,
        bold: true, align: "center", margin: 0,
      });
      s.addText(p.desc, {
        x, y: 2.15, w: 1.9, h: 0.4,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.ice,
        align: "center", margin: 0,
      });
      if (i < pipeline.length - 1) {
        s.addImage({ data: icons.arrow, x: x + 1.95, y: 1.95, w: 0.25, h: 0.25 });
      }
    });

    // Key findings
    s.addText("关键发现", {
      x: 0.8, y: 3.0, w: 4, h: 0.4,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });

    const findings = [
      { title: "帕累托验证", desc: "Top 20%客户贡献了约80%收入，\n长尾分布符合电商行业特征", color: C.accent },
      { title: "季节性明显", desc: "Q4旺季(双11/双12)交易额\n显著高于其他季度", color: C.orange },
      { title: "客户分化", desc: "购买频次和消费金额呈对数正态\n分布，少数高频客户价值突出", color: C.green },
    ];
    findings.forEach((f, i) => {
      const x = 0.8 + i * 3.0;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 3.55, w: 2.8, h: 1.6, fill: { color: C.white },
        shadow: cardShadow(),
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 3.55, w: 2.8, h: 0.06, fill: { color: f.color },
      });
      s.addText(f.title, {
        x: x + 0.15, y: 3.75, w: 2.5, h: 0.35,
        fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, margin: 0,
      });
      s.addText(f.desc, {
        x: x + 0.15, y: 4.1, w: 2.5, h: 0.8,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.bodyText, margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 4: RFM Method
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("RFM分层方法论", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // RFM explanation cards
    const rfm = [
      { letter: "R", name: "Recency", cn: "最近购买距今天数", desc: "数值越小越好\n说明客户近期还在消费", color: C.accent },
      { letter: "F", name: "Frequency", cn: "购买频次", desc: "数值越大越好\n高频客户忠诚度更高", color: C.deepBlue },
      { letter: "M", name: "Monetary", cn: "总消费金额", desc: "数值越大越好\n直接反映客户商业价值", color: C.purple },
    ];
    rfm.forEach((r, i) => {
      const x = 0.8 + i * 3.0;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.2, w: 2.8, h: 2.2, fill: { color: C.white },
        shadow: cardShadow(),
      });
      // Letter circle
      s.addShape(pres.shapes.OVAL, {
        x: x + 0.95, y: 1.35, w: 0.8, h: 0.8, fill: { color: r.color },
      });
      s.addText(r.letter, {
        x: x + 0.95, y: 1.35, w: 0.8, h: 0.8,
        fontSize: 28, fontFace: "Microsoft YaHei", color: C.white,
        bold: true, align: "center", valign: "middle", margin: 0,
      });
      s.addText(r.name, {
        x, y: 2.25, w: 2.8, h: 0.3,
        fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, align: "center", margin: 0,
      });
      s.addText(r.cn, {
        x, y: 2.55, w: 2.8, h: 0.25,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.midGray,
        align: "center", margin: 0,
      });
      s.addText(r.desc, {
        x: x + 0.2, y: 2.85, w: 2.4, h: 0.45,
        fontSize: 10, fontFace: "Microsoft YaHei", color: C.bodyText,
        align: "center", margin: 0,
      });
    });

    // Scoring method
    s.addText("评分方法", {
      x: 0.8, y: 3.7, w: 4, h: 0.35,
      fontSize: 15, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });
    s.addText([
      { text: "R/F/M三个维度各按五分位数打1-5分，5分最优。", options: { breakLine: true, fontSize: 12, color: C.bodyText } },
      { text: "根据R/F/M得分组合，映射到8个业务分群，", options: { breakLine: true, fontSize: 12, color: C.bodyText } },
      { text: "每个分群对应不同的运营策略和资源投入优先级。", options: { fontSize: 12, color: C.bodyText } },
    ], { x: 0.8, y: 4.1, w: 8.4, h: 1.0, fontFace: "Microsoft YaHei", margin: 0 });
  }

  // ========================================
  // SLIDE 5: RFM Segmentation Results
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("RFM分层结果", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Pie chart image
    if (fs.existsSync(IMG("segment_distribution.png"))) {
      s.addImage({
        path: IMG("segment_distribution.png"),
        x: 0.5, y: 1.1, w: 4.5, h: 4.2,
        sizing: { type: "contain", w: 4.5, h: 4.2 },
      });
    }

    // Segment table
    const segments = [
      { name: "冠军用户", n: 816, pct: "17.6%", avgR: 26, avgF: 5.7, avgM: "31,001", color: "059669" },
      { name: "忠诚用户", n: 800, pct: "17.3%", avgR: 77, avgF: 3.1, avgM: "14,599", color: "3498db" },
      { name: "潜力用户", n: 915, pct: "19.7%", avgR: 73, avgF: 1.1, avgM: "2,216", color: "7C3AED" },
      { name: "新用户", n: 29, pct: "0.6%", avgR: 39, avgF: 1.0, avgM: "18,150", color: "1ABC9C" },
      { name: "沉睡用户", n: 624, pct: "13.5%", avgR: 193, avgF: 2.5, avgM: "13,022", color: "D97706" },
      { name: "流失风险", n: 187, pct: "4.0%", avgR: 273, avgF: 2.7, avgM: "16,951", color: "DC2626" },
      { name: "已流失", n: 904, pct: "19.5%", avgR: 260, avgF: 1.0, avgM: "4,210", color: "95A5A6" },
      { name: "其他", n: 359, pct: "7.7%", avgR: 158, avgF: 1.7, avgM: "4,691", color: "BDC3C7" },
    ];

    const headerOpts = { fill: { color: C.navy }, color: C.white, bold: true, fontSize: 9, fontFace: "Microsoft YaHei", align: "center", valign: "middle" };
    const cellOpts = { fontSize: 9, fontFace: "Microsoft YaHei", align: "center", valign: "middle", color: C.darkText };

    const tableRows = [
      [
        { text: "分群", options: headerOpts },
        { text: "人数", options: headerOpts },
        { text: "占比", options: headerOpts },
        { text: "平均R(天)", options: headerOpts },
        { text: "平均F(次)", options: headerOpts },
        { text: "平均M(元)", options: headerOpts },
      ],
    ];
    segments.forEach((seg, i) => {
      const rowFill = i % 2 === 0 ? C.white : C.lightGray;
      const opts = { ...cellOpts, fill: { color: rowFill } };
      tableRows.push([
        { text: seg.name, options: { ...opts, bold: true, color: seg.color } },
        { text: String(seg.n), options: opts },
        { text: seg.pct, options: opts },
        { text: String(seg.avgR), options: opts },
        { text: String(seg.avgF), options: opts },
        { text: seg.avgM, options: opts },
      ]);
    });

    s.addTable(tableRows, {
      x: 5.2, y: 1.1, w: 4.5,
      colW: [0.7, 0.55, 0.55, 0.75, 0.75, 0.85],
      border: { pt: 0.5, color: C.lightGray },
      rowH: [0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35],
    });
  }

  // ========================================
  // SLIDE 6: Segment Radar
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("各分群RFM特征对比", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    if (fs.existsSync(IMG("rfm_radar.png"))) {
      s.addImage({
        path: IMG("rfm_radar.png"),
        x: 0.3, y: 1.0, w: 5.5, h: 4.3,
        sizing: { type: "contain", w: 5.5, h: 4.3 },
      });
    }

    if (fs.existsSync(IMG("rfm_scatter.png"))) {
      s.addImage({
        path: IMG("rfm_scatter.png"),
        x: 5.3, y: 1.0, w: 4.5, h: 4.3,
        sizing: { type: "contain", w: 4.5, h: 4.3 },
      });
    }
  }

  // ========================================
  // SLIDE 7: Operation Strategies
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("分群运营策略建议", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    const strategies = [
      { name: "冠军用户", icon: "crown", color: C.green, strategy: "专属VIP权益、新品优先试用\n生日礼遇、社群KOC培养" },
      { name: "忠诚用户", icon: "heart", color: C.deepBlue, strategy: "会员积分加倍、交叉推荐\n高毛利品类、满减提客单价" },
      { name: "潜力用户", icon: "star", color: C.purple, strategy: "品类推荐扩展购买面\n限时折扣刺激复购频次" },
      { name: "新用户", icon: "userPlus", color: C.accent, strategy: "新客礼包、首单好评返现\n引导关注店铺/加购物车" },
      { name: "沉睡用户", icon: "moon", color: C.orange, strategy: "唤醒短信/push\n专属回归优惠券、热销品推荐" },
      { name: "流失风险", icon: "warning", color: C.red, strategy: "高面额回归券、电话回访\nVIP客户、流失原因调研" },
    ];
    strategies.forEach((st, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const x = 0.6 + col * 3.1;
      const y = 1.15 + row * 2.1;

      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 2.9, h: 1.85, fill: { color: C.white },
        shadow: cardShadow(),
      });
      // Icon circle
      s.addShape(pres.shapes.OVAL, {
        x: x + 0.15, y: y + 0.15, w: 0.55, h: 0.55, fill: { color: st.color },
      });
      s.addImage({ data: icons[st.icon], x: x + 0.25, y: y + 0.25, w: 0.35, h: 0.35 });

      s.addText(st.name, {
        x: x + 0.85, y: y + 0.18, w: 1.8, h: 0.4,
        fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, margin: 0, valign: "middle",
      });
      s.addText(st.strategy, {
        x: x + 0.15, y: y + 0.85, w: 2.6, h: 0.85,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.bodyText, margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 8: Model Results
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("复购预测模型", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Model comparison image
    if (fs.existsSync(IMG("model_comparison.png"))) {
      s.addImage({
        path: IMG("model_comparison.png"),
        x: 0.3, y: 1.1, w: 9.4, h: 4.2,
        sizing: { type: "contain", w: 9.4, h: 4.2 },
      });
    }

    // Footer note
    s.addText("Logistic Regression AUC=0.767  |  特征窗口：2024.1-11月  |  标签窗口：2024.12月", {
      x: 0.5, y: 5.15, w: 9, h: 0.3,
      fontSize: 10, fontFace: "Microsoft YaHei", color: C.midGray,
      align: "center", margin: 0,
    });
  }

  // ========================================
  // SLIDE 9: ROI Simulation
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("业务价值量化：精准发券ROI", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Comparison cards
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.6, y: 1.15, w: 4.2, h: 1.4, fill: { color: C.white },
      shadow: cardShadow(),
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.6, y: 1.15, w: 4.2, h: 0.06, fill: { color: C.red },
    });
    s.addText("全量发券", {
      x: 0.8, y: 1.35, w: 2, h: 0.3,
      fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText, bold: true, margin: 0,
    });
    s.addText([
      { text: "发券量: 4,844张 (全部客户)", options: { breakLine: true, fontSize: 11, color: C.bodyText } },
      { text: "成本: 96,880元  |  利润: -16,120元", options: { fontSize: 11, color: C.red, bold: true } },
    ], { x: 0.8, y: 1.7, w: 3.8, h: 0.7, fontFace: "Microsoft YaHei", margin: 0 });

    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.2, y: 1.15, w: 4.2, h: 1.4, fill: { color: C.white },
      shadow: cardShadow(),
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.2, y: 1.15, w: 4.2, h: 0.06, fill: { color: C.green },
    });
    s.addText("精准发券 (阈值0.1)", {
      x: 5.4, y: 1.35, w: 3, h: 0.3,
      fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText, bold: true, margin: 0,
    });
    s.addText([
      { text: "发券量: 810张 (节省83%)", options: { breakLine: true, fontSize: 11, color: C.bodyText } },
      { text: "成本: 16,200元  |  利润: 25,600元", options: { fontSize: 11, color: C.green, bold: true } },
    ], { x: 5.4, y: 1.7, w: 3.8, h: 0.7, fontFace: "Microsoft YaHei", margin: 0 });

    // ROI simulation chart
    if (fs.existsSync(IMG("roi_simulation.png"))) {
      s.addImage({
        path: IMG("roi_simulation.png"),
        x: 0.3, y: 2.75, w: 9.4, h: 2.6,
        sizing: { type: "contain", w: 9.4, h: 2.6 },
      });
    }
  }

  // ========================================
  // SLIDE 10: Summary
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.navy };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.6, w: 10, h: 1.025, fill: { color: C.deepBlue },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.5, w: 10, h: 0.06, fill: { color: C.accent },
    });

    s.addText("总结与关键结论", {
      x: 0.8, y: 0.4, w: 8, h: 0.6,
      fontSize: 28, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    const conclusions = [
      { num: "01", title: "客户价值高度集中", desc: "Top 20%客户贡献约80%收入，运营资源应优先投入高价值客户群" },
      { num: "02", title: "8个可运营分群", desc: "通过RFM模型将客户分成8个分群，每个群体有明确的运营策略" },
      { num: "03", title: "复购可预测", desc: "Logistic Regression AUC=0.767，特征可解释，适合向业务方交付" },
      { num: "04", title: "精准营销ROI显著", desc: "模型驱动的精准发券比全量发券节省83%成本，利润提升41,720元" },
    ];
    conclusions.forEach((c, i) => {
      const y = 1.3 + i * 0.75;
      s.addText(c.num, {
        x: 0.8, y, w: 0.6, h: 0.5,
        fontSize: 22, fontFace: "Microsoft YaHei", color: C.accent,
        bold: true, margin: 0,
      });
      s.addText(c.title, {
        x: 1.5, y, w: 3, h: 0.3,
        fontSize: 15, fontFace: "Microsoft YaHei", color: C.white,
        bold: true, margin: 0,
      });
      s.addText(c.desc, {
        x: 1.5, y: y + 0.3, w: 7.5, h: 0.35,
        fontSize: 12, fontFace: "Microsoft YaHei", color: C.ice, margin: 0,
      });
    });

    // Tech stack
    s.addText("技术栈: Python  |  Pandas  |  Scikit-learn  |  Plotly  |  Streamlit  |  SQLite", {
      x: 0.8, y: 4.75, w: 8.4, h: 0.35,
      fontSize: 11, fontFace: "Microsoft YaHei", color: C.ice,
      align: "center", margin: 0,
    });
  }

  // ========================================
  // Save
  // ========================================
  const outputPath = path.join(OUTPUT, "电商用户分层与复购预测分析报告.pptx");
  await pres.writeFile({ fileName: outputPath });
  console.log("PPT saved to: " + outputPath);
}

main().catch(console.error);

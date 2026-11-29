/* صفحة لوحة التحكم */
(function (global) {
  "use strict";

  function statCard(value, label, hint, tone) {
    return (
      '<div class="stat-card' + (tone ? " tone-" + tone : "") + '">' +
        '<span class="stat-label">' + label + "</span>" +
        '<span class="stat-value">' + value + "</span>" +
        (hint ? '<span class="stat-hint">' + hint + "</span>" : "") +
      "</div>"
    );
  }

  async function load() {
    const cards = document.getElementById("statCards");
    cards.innerHTML = '<div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div>';

    const [summary, charts, topRisk] = await Promise.all([
      API.request("/api/dashboard/summary"),
      API.request("/api/dashboard/charts"),
      API.request("/api/dashboard/high-risk?limit=5"),
    ]);

    const warn = document.getElementById("modelWarning");
    if (!summary.model_ready) {
      warn.hidden = false;
      warn.innerHTML = "لم يتم العثور على نموذج مُدرَّب. شغّل الأمر <code>python -m app.ml.train</code> ثم أعد تحميل الصفحة.";
    } else if (summary.not_evaluated > 0) {
      warn.hidden = false;
      warn.innerHTML = "يوجد <strong>" + summary.not_evaluated + "</strong> طالبًا لم يُقيَّم بعد. " +
        'اضغط <button class="btn btn-sm btn-primary" id="dashEvaluate">تقييم كل الطلاب</button> لتشغيل التنبؤ عليهم.';
      const btn = document.getElementById("dashEvaluate");
      if (btn) btn.addEventListener("click", runAll);
    } else {
      warn.hidden = true;
    }

    const total = summary.total_students;
    const percent = value => total ? (100 * value / total).toFixed(1) + "%" : "0%";
    cards.innerHTML = statCard(total.toLocaleString("en-US"), "إجمالي الطلاب", "طالب مسجّل", "total") +
      statCard(summary.low.toLocaleString("en-US"), "حالة مستقرة", percent(summary.low), "low") +
      statCard(summary.medium.toLocaleString("en-US"), "إنذار متوسط", percent(summary.medium), "medium") +
      statCard(summary.high.toLocaleString("en-US"), "في خطر مرتفع", percent(summary.high), "high");
    alerts(document.getElementById("dashAlerts"),summary);
    const risk = charts.risk_distribution;
    const colors = {low:"#22bc6b",medium:"#efa92c",high:"#e24750",unknown:"#8393a3"};
    Charts.render("chartRisk",{type:"doughnut",data:{labels:risk.map(r=>r.label),datasets:[{data:risk.map(r=>r.count),backgroundColor:risk.map(r=>colors[r.key] || colors.unknown),borderWidth:0}]},
      options:{cutout:"72%",plugins:{legend:{display:false}}},plugins:[{id:"total",afterDraw(c){const area=c.chartArea; const ctx=c.ctx;ctx.save();ctx.fillStyle="#fff";ctx.textAlign="center";ctx.textBaseline="middle";ctx.font="bold 20px Tahoma";ctx.fillText(total.toLocaleString("en-US"),(area.left+area.right)/2,(area.top+area.bottom)/2);ctx.restore();}}]});
    document.getElementById("riskLegend").innerHTML=risk.map(r=>'<div><i style="background:'+ (colors[r.key]||colors.unknown) +'"></i>'+API.escapeHtml(r.label)+' '+percent(r.count)+'</div>').join("");
    const majors=charts.by_major;
    Charts.render("chartPerformance",{type:"line",data:{labels:majors.map(m=>m.label),datasets:[{label:"متوسط المعدل من 4",data:majors.map(m=>m.avg_gpa),borderColor:"#f2c561",pointBackgroundColor:"#fff4c5",backgroundColor:"rgba(221,173,66,.23)",fill:true,tension:.22}]},
      options:{plugins:{legend:{display:false}},scales:{y:{min:0,max:4,ticks:{color:"#c6d4dd"},grid:{color:"#223c53"}},x:{ticks:{color:"#c6d4dd",maxRotation:15},grid:{color:"#183248"}}}}});
    Charts.groupedBar("chartMajor",
      charts.by_major.map(function (m) { return m.label; }),
      [
        { label: "إجمالي الطلاب", data: charts.by_major.map(function (m) { return m.count; }), color: "#2c5f8a" },
        { label: "خطورة مرتفعة", data: charts.by_major.map(function (m) { return m.high; }), color: "#b83227" },
      ]);

    Charts.bar("chartGpa",
      charts.gpa_distribution.map(function (g) { return g.label; }),
      charts.gpa_distribution.map(function (g) { return g.count; }),
      { label: "عدد الطلاب" });

    Charts.bar("chartAttendance",
      charts.attendance_distribution.map(function (a) { return a.label; }),
      charts.attendance_distribution.map(function (a) { return a.count; }),
      { label: "عدد الطلاب", colors: "#1a7f6b" });

    Charts.doughnut("chartEngagement",
      charts.engagement_levels.map(function (e) { return e.label; }),
      charts.engagement_levels.map(function (e) { return e.count; }),
      ["#b83227", "#b7791f", "#1a7f6b"]);

    Charts.groupedBar("chartYear",
      charts.by_year.map(function (y) { return y.label; }),
      [
        { label: "إجمالي الطلاب", data: charts.by_year.map(function (y) { return y.count; }), color: "#7aa9c9" },
        { label: "خطورة مرتفعة", data: charts.by_year.map(function (y) { return y.high; }), color: "#b83227" },
      ]);

    /* جدول أعلى الطلاب خطورة */
    const table = document.getElementById("topRiskTable");
    let html = "<thead><tr><th>رقم الطالب</th><th>الاسم</th><th>التخصص</th><th>المعدل</th>" +
      "<th>الحضور</th><th>احتمال التسرب</th><th>الخطورة</th><th></th></tr></thead><tbody>";
    if (!topRisk.length) {
      html += UI.empty(8, "لا يوجد طلاب بمستوى خطورة مرتفع حاليًا.");
    } else {
      topRisk.forEach(function (s) {
        html += "<tr>" +
          "<td><code>" + API.escapeHtml(s.student_id) + "</code></td>" +
          "<td>" + API.escapeHtml(s.full_name) + "</td>" +
          "<td>" + API.escapeHtml(s.major) + "</td>" +
          "<td>" + API.num(s.gpa) + "</td>" +
          "<td>" + API.num(s.attendance_rate, 1) + "%</td>" +
          "<td>" + progress(s.probability) + "</td>" +
          "<td>" + API.riskBadge(s.risk_level) + "</td>" +
          '<td><button class="btn btn-xs" data-shap="' + API.escapeHtml(s.student_id) + '">التفسير</button></td>' +
          "</tr>";
      });
    }
    table.innerHTML = html + "</tbody>";
    table.querySelectorAll("[data-shap]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        navigate("shap");
        document.getElementById("shapStudentId").value = btn.dataset.shap;
        document.getElementById("runShapBtn").click();
      });
    });
  }

  function progress(p) {
    const raw = (p || 0) * 100;
    const v = Math.round(raw);
    // تجنّب عرض 100% لاحتمالية أقل من الواحد الصحيح
    const label = raw >= 99.95 && raw < 100 ? "99.9" : raw.toFixed(1);
    const tone = v >= 70 ? "high" : v >= 40 ? "medium" : "low";
    return '<div class="progress"><div class="progress-bar tone-' + tone + '" style="width:' + v + '%"></div>' +
      '<span class="progress-text">' + label + "%</span></div>";
  }

  async function runAll() {
    API.toast("جارٍ تقييم جميع الطلاب...");
    try {
      const res = await API.request("/api/predict/all", { method: "POST" });
      API.toast("تم تقييم " + res.processed + " طالبًا.", "success");
      load();
    } catch (err) {
      API.toast(err.message, "error");
    }
  }

  function alerts(node,s) {
    const rows=[["high",s.high,"طالبًا في مستوى الخطر المرتفع","students"],["medium",s.low_attendance_count,"طالبًا يقل حضورهم عن ٧٥٪","students"],["medium",s.low_gpa_count,"طالبًا بمعدل أقل من ٢","reports"],["total",s.not_evaluated,"طالبًا بانتظار التقييم","predict"]];
    node.replaceChildren();
    rows.forEach(([tone,n,label,page])=>{
      const button=document.createElement("button");button.className="signal tone-"+tone;
      button.textContent=n.toLocaleString("en-US")+" "+label;
      button.onclick=()=>navigate(page);node.appendChild(button);
    });
  }
  global.PageDashboard = { alerts:alerts, load: load, progress: progress, runAll: runAll };
})(window);

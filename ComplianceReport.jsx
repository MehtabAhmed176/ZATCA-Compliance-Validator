const STATUS_COLORS = {
  COMPLIANT: { bg: "#dcfce7", text: "#166534", border: "#86efac" },
  NON_COMPLIANT: { bg: "#fee2e2", text: "#991b1b", border: "#fca5a5" },
  PARTIAL: { bg: "#fef9c3", text: "#854d0e", border: "#fde047" },
};

const CHECK_COLORS = {
  PASS: { bg: "#f0fdf4", border: "#22c55e", icon: "✓", iconColor: "#16a34a" },
  FAIL: { bg: "#fff1f2", border: "#f43f5e", icon: "✗", iconColor: "#e11d48" },
  WARNING: { bg: "#fffbeb", border: "#f59e0b", icon: "⚠", iconColor: "#d97706" },
};

export default function ComplianceReport({ report }) {
  const statusColor = STATUS_COLORS[report.compliance_status];
  const scorePercent = Math.round((report.passed / report.total) * 100);

  return (
    <div style={{ marginTop: "1.5rem" }}>

      {/* Header card */}
      <div style={{ background: "white", borderRadius: 12, border: "1px solid #e2e8f0", padding: "1.5rem", marginBottom: 16 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 12 }}>
          <div>
            <div style={{ fontSize: 13, color: "#64748b", marginBottom: 4 }}>{report.invoice_id} · {report.invoice_date || "No date"}</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#1a1a2e" }}>ZATCA Compliance Report</div>
          </div>
          <span style={{ background: statusColor.bg, color: statusColor.text, border: `1px solid ${statusColor.border}`, borderRadius: 99, padding: "4px 14px", fontSize: 13, fontWeight: 600 }}>
            {report.compliance_status.replace("_", " ")}
          </span>
        </div>

        {/* Score bar */}
        <div style={{ marginTop: "1.25rem" }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, color: "#64748b", marginBottom: 6 }}>
            <span>Compliance score</span>
            <span style={{ fontWeight: 600, color: "#1a1a2e" }}>{scorePercent}% · {report.score}</span>
          </div>
          <div style={{ background: "#f1f5f9", borderRadius: 99, height: 8, overflow: "hidden" }}>
            <div style={{
              height: "100%",
              width: `${scorePercent}%`,
              borderRadius: 99,
              background: scorePercent === 100 ? "#22c55e" : scorePercent >= 70 ? "#f59e0b" : "#ef4444",
              transition: "width 0.6s ease",
            }} />
          </div>
        </div>

        {/* Metrics */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginTop: "1.25rem" }}>
          {[
            { label: "Passed", value: report.passed, color: "#16a34a" },
            { label: "Failed", value: report.total - report.passed, color: "#e11d48" },
            { label: "Total checks", value: report.total, color: "#1a1a2e" },
          ].map((m) => (
            <div key={m.label} style={{ background: "#f8fafc", borderRadius: 8, padding: "0.75rem 1rem" }}>
              <div style={{ fontSize: 12, color: "#64748b", marginBottom: 2 }}>{m.label}</div>
              <div style={{ fontSize: 22, fontWeight: 700, color: m.color }}>{m.value}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Checks */}
      <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 16 }}>
        {report.validations.map((check, i) => {
          const c = CHECK_COLORS[check.status];
          return (
            <div key={i} style={{ background: c.bg, border: `1px solid ${c.border}`, borderLeft: `4px solid ${c.border}`, borderRadius: "0 8px 8px 0", padding: "0.75rem 1rem", display: "flex", gap: 12, alignItems: "flex-start" }}>
              <span style={{ fontSize: 16, color: c.iconColor, fontWeight: 700, flexShrink: 0, marginTop: 1 }}>{c.icon}</span>
              <div>
                <div style={{ fontWeight: 600, fontSize: 14, color: "#1a1a2e", marginBottom: 2 }}>{check.rule}</div>
                <div style={{ fontSize: 13, color: "#475569" }}>{check.detail}</div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Summary */}
      <div style={{ background: statusColor.bg, border: `1px solid ${statusColor.border}`, borderRadius: 10, padding: "1rem 1.25rem" }}>
        <div style={{ fontSize: 12, fontWeight: 600, color: statusColor.text, marginBottom: 4, textTransform: "uppercase", letterSpacing: "0.05em" }}>Summary</div>
        <div style={{ fontSize: 14, color: statusColor.text, lineHeight: 1.6 }}>{report.summary}</div>
      </div>
    </div>
  );
}

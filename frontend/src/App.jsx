import { useState } from "react";
import UploadZone from "./components/UploadZone";
import ComplianceReport from "./components/ComplianceReport";

export default function App() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async (file) => {
    setLoading(true);
    setError(null);
    setReport(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/api/validate", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Validation failed");
      }

      const data = await res.json();
      setReport(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f5f5f5", fontFamily: "Inter, sans-serif" }}>
      <header style={{ background: "#1a1a2e", color: "white", padding: "1rem 2rem", display: "flex", alignItems: "center", gap: "12px" }}>
        <div style={{ width: 36, height: 36, background: "#e8c44a", borderRadius: 8, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, color: "#1a1a2e", fontSize: 14 }}>Z</div>
        <div>
          <div style={{ fontWeight: 600, fontSize: 16 }}>ZATCA Compliance Validator</div>
          <div style={{ fontSize: 12, opacity: 0.7 }}>Saudi Arabia Phase 2 · Fatoora</div>
        </div>
      </header>

      <main style={{ maxWidth: 860, margin: "2rem auto", padding: "0 1.5rem" }}>
        <UploadZone onUpload={handleUpload} loading={loading} />

        {error && (
          <div style={{ marginTop: "1.5rem", background: "#fee2e2", border: "1px solid #fca5a5", borderRadius: 10, padding: "1rem 1.25rem", color: "#991b1b", fontSize: 14 }}>
            {error}
          </div>
        )}

        {report && <ComplianceReport report={report} />}
      </main>
    </div>
  );
}
import { useRef, useState } from "react";

export default function UploadZone({ onUpload, loading }) {
  const inputRef = useRef();
  const [dragging, setDragging] = useState(false);

  const handleFile = (file) => {
    if (file && file.type === "application/pdf") {
      onUpload(file);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    handleFile(file);
  };

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      onClick={() => !loading && inputRef.current.click()}
      style={{
        border: `2px dashed ${dragging ? "#1a1a2e" : "#cbd5e1"}`,
        borderRadius: 12,
        padding: "3rem 2rem",
        textAlign: "center",
        cursor: loading ? "not-allowed" : "pointer",
        background: dragging ? "#f0f4ff" : "white",
        transition: "all 0.2s",
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf"
        style={{ display: "none" }}
        onChange={(e) => handleFile(e.target.files[0])}
      />

      {loading ? (
        <>
          <div style={{ fontSize: 32, marginBottom: 12 }}>⏳</div>
          <div style={{ fontWeight: 600, color: "#1a1a2e", marginBottom: 4 }}>Validating invoice...</div>
          <div style={{ fontSize: 13, color: "#64748b" }}>Running through ZATCA compliance checks</div>
        </>
      ) : (
        <>
          <div style={{ fontSize: 36, marginBottom: 12 }}>📄</div>
          <div style={{ fontWeight: 600, color: "#1a1a2e", marginBottom: 4 }}>Drop your invoice PDF here</div>
          <div style={{ fontSize: 13, color: "#64748b" }}>or click to browse · PDF only</div>
        </>
      )}
    </div>
  );
}
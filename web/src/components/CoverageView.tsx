import React, { useState } from "react";
import { CheckCircle2, FileText } from "lucide-react";
import type { CourseData } from "../types";

interface CoverageViewProps {
  course: CourseData;
}

export const CoverageView: React.FC<CoverageViewProps> = ({ course }) => {
  const [filter, setFilter] = useState<"all" | "geron" | "ramalho">("all");
  const [query, setQuery] = useState("");

  const filtered = course.coverage_rows.filter((row) => {
    if (filter === "geron" && !row.file.includes("9e0b5f63e42a71d0a3954af0add8e53b")) {
      return false;
    }
    if (filter === "ramalho" && !row.file.includes("Рамальо")) {
      return false;
    }
    if (query.trim()) {
      const q = query.toLowerCase();
      return (
        row.section.toLowerCase().includes(q) ||
        row.pages.toLowerCase().includes(q) ||
        row.lessons_tasks.toLowerCase().includes(q)
      );
    }
    return true;
  });

  return (
    <div>
      <div style={{ marginBottom: 18 }}>
        <h1 style={{ margin: "0 0 6px", fontSize: "1.55rem" }}>
          Таблица покрытия обязательных PDF-источников
        </h1>
        <p style={{ margin: 0, color: "var(--ink-secondary)" }}>
          Оба PDF обработаны полностью от титульной страницы до приложений. Указаны номера страниц PDF и печатные страницы там, где они отличаются.
        </p>
      </div>

      <div className="stats-grid">
        {course.pdf_sources.map((src) => (
          <div key={src.id} className="card">
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
              <FileText size={18} color="var(--accent)" />
              <strong className="mono" style={{ fontSize: "0.86rem" }}>
                {src.filename}
              </strong>
            </div>
            <div style={{ fontWeight: 700, fontSize: "1rem", marginBottom: 4 }}>
              {src.author} — «{src.title}»
            </div>
            <div style={{ fontSize: "0.84rem", color: "var(--ink-secondary)", marginBottom: 8 }}>
              {src.edition} · <strong>{src.pdf_pages} стр. PDF</strong>
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--ink-muted)" }}>
              <div>{src.page_note}</div>
              <div style={{ marginTop: 4 }}>{src.ocr_note}</div>
            </div>
          </div>
        ))}
      </div>

      <div className="card">
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 10,
            flexWrap: "wrap",
            marginBottom: 14,
          }}
        >
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <button
              className={`btn btn-sm ${filter === "all" ? "btn-primary" : ""}`}
              onClick={() => setFilter("all")}
            >
              Все ({course.coverage_rows.length})
            </button>
            <button
              className={`btn btn-sm ${filter === "geron" ? "btn-primary" : ""}`}
              onClick={() => setFilter("geron")}
            >
              О. Жерон (ML / DL)
            </button>
            <button
              className={`btn btn-sm ${filter === "ramalho" ? "btn-primary" : ""}`}
              onClick={() => setFilter("ramalho")}
            >
              Л. Рамальо (Python)
            </button>
          </div>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Поиск по главе, теме или уроку..."
            style={{
              padding: "7px 11px",
              borderRadius: 8,
              border: "1px solid var(--border-strong)",
              minWidth: 240,
              fontSize: "0.88rem",
            }}
          />
        </div>

        <div className="md-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Файл</th>
                <th>Глава или подраздел</th>
                <th>Страницы PDF</th>
                <th>Уроки и задания</th>
                <th>Статус</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((row, idx) => (
                <tr key={idx}>
                  <td style={{ fontSize: "0.82rem", minWidth: 200 }}>{row.file}</td>
                  <td>{row.section}</td>
                  <td className="mono" style={{ whiteSpace: "nowrap", fontSize: "0.82rem" }}>
                    {row.pages}
                  </td>
                  <td style={{ fontSize: "0.84rem" }}>{row.lessons_tasks}</td>
                  <td>
                    <span className="badge badge-emerald">
                      <CheckCircle2 size={13} /> {row.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

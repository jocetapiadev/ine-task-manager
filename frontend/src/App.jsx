import { useEffect, useState } from "react";

const API_URL = "http://127.0.0.1:8000/api/tasks/";
const STATS_URL = "http://127.0.0.1:8000/api/stats/";

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [stats, setStats] = useState(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState("todas");

  const fetchTasks = async () => {
    try {
      const res = await fetch(API_URL);
      const data = await res.json();
      setTasks(data);
    } catch (err) {
      console.error("Error cargando tareas:", err);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch(STATS_URL);
      const data = await res.json();
      setStats(data);
    } catch (err) {
      console.error("Error cargando estadísticas:", err);
    }
  };

  useEffect(() => {
    fetchTasks();
    fetchStats();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setLoading(true);

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, description }),
      });

      const data = await res.json();

      if (!res.ok) {
        setErrorMsg(
          `${data.error || "Error de validación"} ${data.detail ? `(${data.detail})` : ""}`
        );
      } else {
        setTasks((prev) => [data, ...prev]);
        setTitle("");
        setDescription("");
      }
      await fetchStats();
    } catch (err) {
      setErrorMsg("No se pudo conectar con el servidor backend.");
    } finally {
      setLoading(false);
    }
  };

  const toggleStatus = async (task) => {
    const newStatus = task.status === "pendiente" ? "completada" : "pendiente";
    try {
      const res = await fetch(`${API_URL}${task.id}/`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus }),
      });
      if (res.ok) {
        const updated = await res.json();
        setTasks((prev) => prev.map((t) => (t.id === task.id ? updated : t)));
      }
    } catch (err) {
      console.error("Error actualizando estado:", err);
    }
  };

  const filteredTasks = tasks.filter((t) => {
    if (filter === "pendientes") return t.status === "pendiente";
    if (filter === "completadas") return t.status === "completada";
    return true;
  });

  const maxRecentWords =
    stats?.recent?.length > 0
      ? Math.max(...stats.recent.map((r) => r.word_count), 1)
      : 1;

  return (
    <div style={styles.page}>
      <div style={styles.container}>
        <header style={styles.header}>
          <h1 style={styles.title}>Gestor de Tareas · Ocupación y Desempleo ENE</h1>
          <p style={styles.subtitle}>
            Validación inteligente de indicadores laborales, auditoría y estimación de tendencia
          </p>
        </header>

        <form onSubmit={handleSubmit} style={styles.card}>
          <h2 style={styles.sectionTitle}>Nueva Tarea de Análisis</h2>
          <input
            type="text"
            placeholder="Título (ej. Revisar ocupación en la Región Metropolitana)"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            style={styles.input}
          />
          <textarea
            placeholder="Descripción o dato ENE (ej. Analizar variación de personas ocupadas respecto al trimestre anterior)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={3}
            style={styles.textarea}
          />

          {errorMsg && <div style={styles.errorBox}>🚫 {errorMsg}</div>}

          <button type="submit" disabled={loading} style={styles.button}>
            {loading ? "Validando con Agente IA..." : "Validar y Crear Tarea"}
          </button>
        </form>

        {stats && (
          <section style={styles.card}>
            <div style={styles.statsHeader}>
              <h2 style={styles.sectionTitle}>Estadísticas de Validación en Tiempo Real</h2>
              <span style={styles.totalBadge}>Total intentos: {stats.total}</span>
            </div>

            <div style={styles.kpiGrid}>
              <div style={{ ...styles.kpiCard, borderColor: "#bbf7d0", backgroundColor: "#f0fdf4" }}>
                <div style={{ ...styles.kpiNumber, color: "#15803d" }}>
                  {stats.valid_count} ({stats.valid_pct}%)
                </div>
                <div style={styles.kpiLabel}>Correctas (HTTP 201)</div>
                <div style={styles.kpiSub}>Promedio: {stats.valid_avg_words} palabras</div>
              </div>

              <div style={{ ...styles.kpiCard, borderColor: "#fecaca", backgroundColor: "#fef2f2" }}>
                <div style={{ ...styles.kpiNumber, color: "#b91c1c" }}>
                  {stats.invalid_count} ({stats.invalid_pct}%)
                </div>
                <div style={styles.kpiLabel}>Erróneas (HTTP 400)</div>
                <div style={styles.kpiSub}>Promedio: {stats.invalid_avg_words} palabras</div>
              </div>
            </div>

            {stats.total > 0 && (
              <div style={{ marginTop: "1rem" }}>
                <div style={styles.chartLabel}>Proporción Correctas vs. Erróneas</div>
                <div style={styles.stackedBar}>
                  {stats.valid_pct > 0 && (
                    <div
                      style={{
                        width: `${stats.valid_pct}%`,
                        backgroundColor: "#16a34a",
                        color: "#fff",
                        fontSize: "0.8rem",
                        fontWeight: "600",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                      }}
                    >
                      {stats.valid_pct}%
                    </div>
                  )}
                  {stats.invalid_pct > 0 && (
                    <div
                      style={{
                        width: `${stats.invalid_pct}%`,
                        backgroundColor: "#dc2626",
                        color: "#fff",
                        fontSize: "0.8rem",
                        fontWeight: "600",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                      }}
                    >
                      {stats.invalid_pct}%
                    </div>
                  )}
                </div>
              </div>
            )}

            {stats.recent?.length > 0 && (
              <div style={{ marginTop: "1.25rem" }}>
                <div style={styles.chartLabel}>Longitud en palabras de los últimos envíos</div>
                <div style={{ display: "grid", gap: "0.55rem" }}>
                  {stats.recent.map((item) => {
                    const widthPct = Math.max((item.word_count / maxRecentWords) * 100, 8);
                    return (
                      <div key={item.id} style={styles.barRow}>
                        <div style={styles.barTitle} title={item.title}>
                          {item.is_valid ? "✅" : "🚫"} {item.title}
                        </div>
                        <div style={styles.barTrack}>
                          <div
                            style={{
                              width: `${widthPct}%`,
                              height: "100%",
                              borderRadius: "6px",
                              backgroundColor: item.is_valid ? "#16a34a" : "#dc2626",
                            }}
                          />
                        </div>
                        <div style={styles.barValue}>{item.word_count} pal.</div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </section>
        )}

        <div style={styles.filters}>
          {["todas", "pendientes", "completadas"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              style={{
                ...styles.filterBtn,
                ...(filter === f ? styles.filterBtnActive : {}),
              }}
            >
              {f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>

        <div style={styles.list}>
          {filteredTasks.map((task) => (
            <div
              key={task.id}
              style={{
                ...styles.taskCard,
                borderLeft: `5px solid ${task.status === "completada" ? "#16a34a" : "#f59e0b"}`,
              }}
            >
              <div style={styles.taskTop}>
                <span style={styles.badge}>{task.category}</span>
                {task.trend_direction && (
                  <span style={styles.trendBadge}>
                    Tendencia ENE: <strong>{task.trend_direction.toUpperCase()}</strong>
                    {task.projected_rate ? ` (${task.projected_rate} mil)` : ""}
                  </span>
                )}
              </div>

              <h3
                style={{
                  ...styles.taskTitle,
                  textDecoration: task.status === "completada" ? "line-through" : "none",
                  color: task.status === "completada" ? "#6b7280" : "#111827",
                }}
              >
                {task.title}
              </h3>

              {task.description && <p style={styles.taskDesc}>{task.description}</p>}

              <div style={styles.taskFooter}>
                <span style={styles.statusText}>Estado: {task.status.toUpperCase()}</span>
                <button
                  onClick={() => toggleStatus(task)}
                  style={{
                    ...styles.toggleBtn,
                    backgroundColor: task.status === "completada" ? "#e5e7eb" : "#2563eb",
                    color: task.status === "completada" ? "#374151" : "#ffffff",
                  }}
                >
                  {task.status === "completada" ? "Reabrir" : "Marcar Completada"}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    backgroundColor: "#f3f4f6",
    padding: "2rem 1rem",
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
  },
  container: { maxWidth: "820px", margin: "0 auto" },
  header: { marginBottom: "1.5rem" },
  title: { fontSize: "1.8rem", fontWeight: "700", color: "#111827", margin: 0 },
  subtitle: { color: "#4b5563", marginTop: "0.35rem" },
  card: {
    backgroundColor: "#ffffff",
    padding: "1.5rem",
    borderRadius: "12px",
    boxShadow: "0 1px 3px rgba(0,0,0,0.08)",
    marginBottom: "1.25rem",
  },
  sectionTitle: { fontSize: "1.15rem", marginTop: 0, marginBottom: "0.75rem", color: "#1f2937" },
  input: {
    width: "100%",
    padding: "0.75rem",
    marginBottom: "0.75rem",
    borderRadius: "8px",
    border: "1px solid #d1d5db",
    fontSize: "0.95rem",
    boxSizing: "border-box",
  },
  textarea: {
    width: "100%",
    padding: "0.75rem",
    marginBottom: "0.75rem",
    borderRadius: "8px",
    border: "1px solid #d1d5db",
    fontSize: "0.95rem",
    boxSizing: "border-box",
  },
  errorBox: {
    backgroundColor: "#fef2f2",
    color: "#b91c1c",
    border: "1px solid #fecaca",
    padding: "0.75rem",
    borderRadius: "8px",
    marginBottom: "0.75rem",
    fontSize: "0.9rem",
  },
  button: {
    width: "100%",
    padding: "0.8rem",
    backgroundColor: "#1d4ed8",
    color: "#ffffff",
    border: "none",
    borderRadius: "8px",
    fontWeight: "600",
    fontSize: "0.95rem",
    cursor: "pointer",
  },
  statsHeader: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: "0.75rem",
  },
  totalBadge: {
    backgroundColor: "#f3f4f6",
    color: "#374151",
    padding: "0.25rem 0.7rem",
    borderRadius: "999px",
    fontSize: "0.82rem",
    fontWeight: "600",
  },
  kpiGrid: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: "0.9rem",
  },
  kpiCard: {
    padding: "1rem",
    borderRadius: "10px",
    border: "1px solid",
  },
  kpiNumber: { fontSize: "1.4rem", fontWeight: "700" },
  kpiLabel: { fontSize: "0.9rem", fontWeight: "600", color: "#1f2937", marginTop: "0.2rem" },
  kpiSub: { fontSize: "0.82rem", color: "#4b5563", marginTop: "0.25rem" },
  chartLabel: {
    fontSize: "0.85rem",
    fontWeight: "600",
    color: "#374151",
    marginBottom: "0.45rem",
  },
  stackedBar: {
    display: "flex",
    height: "24px",
    borderRadius: "8px",
    overflow: "hidden",
    backgroundColor: "#e5e7eb",
  },
  barRow: {
    display: "grid",
    gridTemplateColumns: "190px 1fr 55px",
    alignItems: "center",
    gap: "0.6rem",
    fontSize: "0.85rem",
  },
  barTitle: {
    whiteSpace: "nowrap",
    overflow: "hidden",
    textOverflow: "ellipsis",
    color: "#1f2937",
  },
  barTrack: {
    height: "12px",
    backgroundColor: "#f3f4f6",
    borderRadius: "6px",
    overflow: "hidden",
  },
  barValue: { textAlign: "right", fontWeight: "600", color: "#374151" },
  filters: { display: "flex", gap: "0.5rem", marginBottom: "1rem" },
  filterBtn: {
    padding: "0.5rem 1rem",
    borderRadius: "8px",
    border: "1px solid #d1d5db",
    backgroundColor: "#ffffff",
    cursor: "pointer",
    fontWeight: "500",
  },
  filterBtnActive: {
    backgroundColor: "#111827",
    color: "#ffffff",
    borderColor: "#111827",
  },
  list: { display: "grid", gap: "1rem" },
  taskCard: {
    backgroundColor: "#ffffff",
    padding: "1.25rem",
    borderRadius: "10px",
    boxShadow: "0 1px 2px rgba(0,0,0,0.06)",
  },
  taskTop: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    flexWrap: "wrap",
    gap: "0.5rem",
    marginBottom: "0.5rem",
  },
  badge: {
    backgroundColor: "#eff6ff",
    color: "#1d4ed8",
    padding: "0.25rem 0.65rem",
    borderRadius: "999px",
    fontSize: "0.8rem",
    fontWeight: "600",
  },
  trendBadge: {
    backgroundColor: "#fef3c7",
    color: "#92400e",
    padding: "0.25rem 0.65rem",
    borderRadius: "999px",
    fontSize: "0.8rem",
  },
  taskTitle: { margin: "0.25rem 0", fontSize: "1.1rem" },
  taskDesc: { color: "#4b5563", fontSize: "0.92rem", margin: "0.4rem 0 0.8rem" },
  taskFooter: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: "0.75rem",
  },
  statusText: { fontSize: "0.8rem", fontWeight: "600", color: "#6b7280" },
  toggleBtn: {
    padding: "0.45rem 0.9rem",
    border: "none",
    borderRadius: "6px",
    fontWeight: "600",
    fontSize: "0.85rem",
    cursor: "pointer",
  },
};

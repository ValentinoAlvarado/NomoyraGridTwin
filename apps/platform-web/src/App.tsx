import { useEffect, useMemo, useState, type FormEvent } from "react";
import { beginOidcLogin, completeOidcCallback, oidcConfigured, signOutOidc } from "./auth";
import {
  health,
  listAssets,
  listDevices,
  listMeasurements,
  listSignals,
  listSites,
  type Asset,
  type Device,
  type MeasurementEvent,
  type Signal,
  type Site
} from "./api";

type View = "overview" | "assets" | "devices" | "signals" | "measurements";

const views: { id: View; label: string; short: string }[] = [
  { id: "overview", label: "Resumen", short: "OV" },
  { id: "assets", label: "Activos", short: "AS" },
  { id: "devices", label: "Dispositivos", short: "DV" },
  { id: "signals", label: "Señales", short: "SG" },
  { id: "measurements", label: "Mediciones", short: "ME" }
];

function formatTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "—" : new Intl.DateTimeFormat("es-PE", {
    dateStyle: "medium",
    timeStyle: "medium"
  }).format(date);
}

function StatusPill({ value }: { value: string }) {
  const tone = ["GOOD", "OPERATIONAL", "ready", "alive"].includes(value)
    ? "good"
    : ["UNCERTAIN", "PLANNED", "UNKNOWN", "DEGRADED"].includes(value)
      ? "warn"
      : ["BAD", "STALE", "NOT_AVAILABLE", "FAILED"].includes(value)
        ? "bad"
        : "neutral";
  return <span className={`status-pill ${tone}`}>{value}</span>;
}

function EmptyState({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="empty-state">
      <div className="empty-mark">∅</div>
      <strong>{title}</strong>
      <p>{detail}</p>
    </div>
  );
}

export default function App() {
  const [apiBase] = useState(import.meta.env.VITE_PLATFORM_API_BASE_URL || "http://127.0.0.1:8000");
  const [live, setLive] = useState("checking");
  const [ready, setReady] = useState("checking");
  const [tokenInput, setTokenInput] = useState("");
  const [token, setToken] = useState("");
  const [sites, setSites] = useState<Site[]>([]);
  const [selectedSiteId, setSelectedSiteId] = useState("");
  const [assets, setAssets] = useState<Asset[]>([]);
  const [devices, setDevices] = useState<Device[]>([]);
  const [signals, setSignals] = useState<Signal[]>([]);
  const [measurements, setMeasurements] = useState<MeasurementEvent[]>([]);
  const [view, setView] = useState<View>("overview");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([
      health("/health/live"),
      health("/health/ready")
    ]).then(([liveResult, readyResult]) => {
      if (!active) return;
      setLive(liveResult.status || "unknown");
      setReady(readyResult.status || "unknown");
    }).catch(() => {
      if (!active) return;
      setLive("unavailable");
      setReady("unavailable");
    });
    return () => { active = false; };
  }, []);

  async function activateSession(candidate: string) {
    setLoading(true);
    setError("");
    try {
      const result = await listSites(candidate);
      setToken(candidate);
      setSites(result);
      setSelectedSiteId(result[0]?.site_id || "");
      setTokenInput("");
      setLastUpdated(new Date().toISOString());
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "No se pudo autenticar contra Platform API.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;
    void completeOidcCallback().then(async candidate => {
      if (active && candidate) await activateSession(candidate);
    }).catch(cause => {
      if (active) setError(cause instanceof Error ? cause.message : "Falló el callback OIDC.");
    });
    return () => { active = false; };
  }, []);

  async function connect(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const candidate = tokenInput.trim();
    if (!candidate) {
      setError("Introduce un bearer token emitido por el proveedor de identidad.");
      return;
    }
    await activateSession(candidate);
  }

  async function loginWithOidc() {
    setError("");
    try {
      await beginOidcLogin();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "No se pudo iniciar OIDC.");
    }
  }

  function disconnect() {
    setToken("");
    setTokenInput("");
    setSites([]);
    setSelectedSiteId("");
    setAssets([]);
    setDevices([]);
    setSignals([]);
    setMeasurements([]);
    setError("");
    if (oidcConfigured) {
      void signOutOidc().catch(cause => {
        setError(cause instanceof Error ? cause.message : "No se pudo cerrar la sesión OIDC.");
      });
    }
  }

  async function refresh(siteId = selectedSiteId) {
    if (!token || !siteId) return;
    setLoading(true);
    setError("");
    try {
      const [nextAssets, nextDevices, nextSignals, nextMeasurements] = await Promise.all([
        listAssets(token, siteId),
        listDevices(token, siteId),
        listSignals(token, siteId),
        listMeasurements(token, siteId)
      ]);
      setAssets(nextAssets);
      setDevices(nextDevices);
      setSignals(nextSignals);
      setMeasurements(nextMeasurements);
      setLastUpdated(new Date().toISOString());
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "No se pudieron actualizar los datos.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!token || !selectedSiteId) {
      setAssets([]);
      setDevices([]);
      setSignals([]);
      setMeasurements([]);
      return;
    }
    void refresh(selectedSiteId);
    // refresh intentionally follows the selected site and current access token.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, selectedSiteId]);

  const selectedSite = sites.find(site => site.site_id === selectedSiteId);
  const signalNames = useMemo(
    () => new Map(signals.map(signal => [signal.signal_id, signal.semantic_name])),
    [signals]
  );

  const title = views.find(item => item.id === view)?.label || "Resumen";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-lockup">
          <div className="brand-glyph">N</div>
          <div>
            <div className="brand-name">NOMOYRA</div>
            <div className="brand-subtitle">GRID TWIN</div>
          </div>
        </div>
        <div className="nav-label">PLATAFORMA</div>
        <nav className="side-nav" aria-label="Navegación principal">
          {views.map(item => (
            <button
              className={view === item.id ? "nav-item active" : "nav-item"}
              key={item.id}
              onClick={() => setView(item.id)}
              type="button"
            >
              <span className="nav-code">{item.short}</span>
              {item.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-footer">
          <span className="live-dot" />
          <span>Supervisión de solo lectura</span>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div>
            <div className="eyebrow">ENERGY OPERATIONS / PLATFORM</div>
            <h1>{title}</h1>
          </div>
          <div className="topbar-actions">
            <div className="api-health">
              <span className={live === "alive" ? "health-dot on" : "health-dot"} />
              API <strong>{live}</strong>
              <span className="health-separator" />
              DB <strong>{ready}</strong>
            </div>
            {token ? (
              <button className="button button-quiet" onClick={disconnect} type="button">Desconectar</button>
            ) : null}
          </div>
        </header>

        <section className="content">
          {!token ? (
            <div className="connect-layout">
              <div className="connect-copy">
                <div className="kicker">PLATFORM ACCESS</div>
                <h2>Conecta con el estado operativo de tu sistema energético.</h2>
                <p>
                  Consulta inventario, dispositivos, señales y mediciones normalizadas.
                  Esta consola no envía órdenes a inversores, PCS ni baterías.
                </p>
                <div className="capability-list">
                  <span><b>01</b> Inventario semántico</span>
                  <span><b>02</b> Calidad y procedencia</span>
                  <span><b>03</b> Históricos de medición</span>
                </div>
              </div>
              <div className="connect-card">
                <div className="card-kicker">{oidcConfigured ? "OPENID CONNECT / PKCE" : "DEVELOPMENT ACCESS"}</div>
                <h3>Conectar sesión</h3>
                {oidcConfigured ? (
                  <>
                    <p>Inicia sesión con el proveedor de identidad configurado. El flujo utiliza Authorization Code + PKCE y un cliente público, sin client secret en el navegador.</p>
                    <button className="button button-primary" disabled={loading} onClick={() => void loginWithOidc()} type="button">
                      {loading ? "Conectando…" : "Iniciar sesión"}
                    </button>
                    <div className="security-note">
                      El access token sólo permanece en memoria. El almacenamiento de usuario OIDC es volátil; sessionStorage conserva únicamente el estado temporal del intercambio PKCE durante la redirección.
                    </div>
                  </>
                ) : (
                  <>
                    <p>OIDC no está configurado. Para desarrollo local, utiliza un bearer RS256 de corta duración emitido por tu IdP.</p>
                    <form onSubmit={connect}>
                      <label htmlFor="bearer-token">Bearer token</label>
                      <input
                        id="bearer-token"
                        type="password"
                        autoComplete="off"
                        spellCheck={false}
                        value={tokenInput}
                        onChange={event => setTokenInput(event.target.value)}
                        placeholder="Pega aquí un token real de desarrollo"
                      />
                      <button className="button button-primary" disabled={loading} type="submit">
                        {loading ? "Verificando…" : "Conectar"}
                      </button>
                    </form>
                    <div className="security-note">
                      El token permanece en memoria durante esta sesión. No se guarda en localStorage, sessionStorage ni cookies.
                    </div>
                  </>
                )}
                {error ? <div className="error-banner">{error}</div> : null}
                <div className="endpoint-note">API endpoint <code>{apiBase}</code></div>
              </div>
            </div>
          ) : (
            <>
              <div className="context-bar">
                <div className="site-context">
                  <span className="context-label">SITE CONTEXT</span>
                  <select
                    aria-label="Seleccionar site"
                    value={selectedSiteId}
                    onChange={event => setSelectedSiteId(event.target.value)}
                  >
                    {sites.length === 0 ? <option value="">Sin sites registrados</option> : null}
                    {sites.map(site => <option value={site.site_id} key={site.site_id}>{site.name}</option>)}
                  </select>
                  {selectedSite ? <StatusPill value={selectedSite.lifecycle_state} /> : null}
                </div>
                <div className="context-actions">
                  <span className="updated-time">{lastUpdated ? `Actualizado ${formatTime(lastUpdated)}` : "Sin actualización"}</span>
                  <button className="button button-quiet" disabled={loading || !selectedSiteId} onClick={() => void refresh()} type="button">
                    {loading ? "Actualizando…" : "Actualizar"}
                  </button>
                </div>
              </div>

              {error ? <div className="error-banner page-error">{error}</div> : null}

              {sites.length === 0 ? (
                <EmptyState
                  title="No hay sites visibles para esta identidad"
                  detail="Verifica el tenant_id y los site_ids de los claims del token, además del registro de sites en Platform API."
                />
              ) : (
                <>
                  <div className="metric-grid">
                    <Metric label="Sites accesibles" value={sites.length} hint="scope de identidad" />
                    <Metric label="Activos" value={assets.length} hint="registro del site" />
                    <Metric label="Dispositivos" value={devices.length} hint="interfaces registradas" />
                    <Metric label="Señales" value={signals.length} hint="contratos semánticos" />
                    <Metric label="Eventos" value={measurements.length} hint="últimos 200 registros" />
                  </div>

                  {view === "overview" ? (
                    <div className="overview-grid">
                      <section className="panel panel-wide">
                        <PanelHeader title="Últimas mediciones" subtitle="Eventos normalizados recibidos por Platform API" />
                        {measurements.length ? (
                          <MeasurementTable measurements={measurements.slice(0, 12)} signalNames={signalNames} />
                        ) : (
                          <EmptyState title="Todavía no hay mediciones" detail="La API está conectada; el site seleccionado aún no expone eventos para esta identidad." />
                        )}
                      </section>
                      <section className="panel">
                        <PanelHeader title="Perfil del sistema" subtitle="Configuración registrada" />
                        {selectedSite ? (
                          <div className="detail-list">
                            <Detail label="Perfil" value={selectedSite.profile} />
                            <Detail label="Zona horaria" value={selectedSite.timezone} />
                            <Detail label="Ciclo de vida" value={selectedSite.lifecycle_state} />
                            <Detail label="Versión" value={selectedSite.configuration_version || "No declarada"} />
                          </div>
                        ) : <EmptyState title="Sin contexto" detail="Selecciona un site." />}
                        <div className="read-only-callout">
                          <strong>Command plane bloqueado</strong>
                          <span>Esta consola sólo consulta datos. No contiene interfaces de actuación.</span>
                        </div>
                      </section>
                    </div>
                  ) : null}

                  {view === "assets" ? (
                    <section className="panel">
                      <PanelHeader title="Registro de activos" subtitle="Entidades físicas y lógicas asociadas al site" />
                      {assets.length ? <AssetTable assets={assets} /> : <EmptyState title="Sin activos" detail="No hay activos registrados para este site." />}
                    </section>
                  ) : null}

                  {view === "devices" ? (
                    <section className="panel">
                      <PanelHeader title="Dispositivos" subtitle="Interfaces de adquisición y controladores registrados" />
                      {devices.length ? <DeviceTable devices={devices} /> : <EmptyState title="Sin dispositivos" detail="No hay dispositivos registrados para este site." />}
                    </section>
                  ) : null}

                  {view === "signals" ? (
                    <section className="panel">
                      <PanelHeader title="Catálogo semántico" subtitle="Magnitudes, unidades y dirección de señal" />
                      {signals.length ? <SignalTable signals={signals} /> : <EmptyState title="Sin señales" detail="No hay señales registradas para este site." />}
                    </section>
                  ) : null}

                  {view === "measurements" ? (
                    <section className="panel">
                      <PanelHeader title="Histórico de telemetría" subtitle="Últimos eventos disponibles para el site" />
                      {measurements.length ? <MeasurementTable measurements={measurements} signalNames={signalNames} /> : <EmptyState title="Sin mediciones" detail="No se han recibido eventos para este site." />}
                    </section>
                  ) : null}
                </>
              )}
            </>
          )}
          <footer className="page-footer">
            <span>NOMOYRA GRID TWIN · PLATFORM</span>
            <span>READ-ONLY INTERFACE · API {apiBase}</span>
          </footer>
        </section>
      </main>
    </div>
  );
}

function Metric({ label, value, hint }: { label: string; value: number; hint: string }) {
  return (
    <div className="metric-card">
      <span>{label}</span>
      <strong>{value.toLocaleString("es-PE")}</strong>
      <small>{hint}</small>
    </div>
  );
}

function PanelHeader({ title, subtitle }: { title: string; subtitle: string }) {
  return <div className="panel-header"><div><h2>{title}</h2><p>{subtitle}</p></div><span className="panel-marker">NG / 01</span></div>;
}

function Detail({ label, value }: { label: string; value: string }) {
  return <div className="detail-row"><span>{label}</span><strong>{value}</strong></div>;
}

function AssetTable({ assets }: { assets: Asset[] }) {
  return <div className="table-wrap"><table><thead><tr><th>Activo</th><th>Tipo</th><th>Fabricante / Modelo</th><th>Estado</th><th>ID</th></tr></thead><tbody>
    {assets.map(asset => <tr key={asset.asset_id}><td className="primary-cell">{asset.name}</td><td>{asset.asset_type}</td><td>{[asset.manufacturer, asset.model].filter(Boolean).join(" / ") || "—"}</td><td><StatusPill value={asset.lifecycle_state} /></td><td><code>{asset.asset_id.slice(0, 8)}…</code></td></tr>)}
  </tbody></table></div>;
}

function DeviceTable({ devices }: { devices: Device[] }) {
  return <div className="table-wrap"><table><thead><tr><th>Dispositivo</th><th>Tipo</th><th>Protocolo</th><th>Firmware</th><th>Estado</th></tr></thead><tbody>
    {devices.map(device => <tr key={device.device_id}><td className="primary-cell">{[device.manufacturer, device.model].filter(Boolean).join(" ") || device.device_id.slice(0, 8)}</td><td>{device.device_type}</td><td>{device.protocol}</td><td>{device.firmware_version || "—"}</td><td><StatusPill value={device.communication_state} /></td></tr>)}
  </tbody></table></div>;
}

function SignalTable({ signals }: { signals: Signal[] }) {
  return <div className="table-wrap"><table><thead><tr><th>Nombre semántico</th><th>Magnitud</th><th>Unidad</th><th>Tipo</th><th>Dirección</th><th>Periodo</th></tr></thead><tbody>
    {signals.map(signal => <tr key={signal.signal_id}><td className="primary-cell">{signal.semantic_name}</td><td>{signal.quantity_kind}</td><td>{signal.unit}</td><td>{signal.value_type}</td><td>{signal.direction}</td><td>{signal.expected_period_ms ? `${signal.expected_period_ms} ms` : "—"}</td></tr>)}
  </tbody></table></div>;
}

function MeasurementTable({ measurements, signalNames }: { measurements: MeasurementEvent[]; signalNames: Map<string, string> }) {
  return <div className="table-wrap"><table><thead><tr><th>Señal</th><th>Valor</th><th>Adquirido</th><th>Calidad</th><th>Procedencia</th><th>Origen</th></tr></thead><tbody>
    {measurements.map(event => <tr key={event.event_id}><td className="primary-cell">{signalNames.get(event.signal_id) || event.signal_id.slice(0, 8)}</td><td className="value-cell">{String(event.value)} <small>{event.unit}</small></td><td>{formatTime(event.timestamp_acquired)}</td><td><StatusPill value={event.quality} /></td><td>{event.provenance}</td><td>{event.source_protocol}</td></tr>)}
  </tbody></table></div>;
}

import { useCallback, useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { ApiError, api, type LocalAi } from "../api";
import { useToast } from "./Toast";

const BUSY = new Set(["verificando", "iniciando", "instalando", "baixando"]);

export function useLocalAi(enabled = true): [LocalAi | null, () => void, (next: LocalAi) => void] {
  const [state, setState] = useState<LocalAi | null>(null);
  const load = useCallback(() => {
    api.localAi().then(setState).catch(() => undefined);
  }, []);
  useEffect(() => {
    if (!enabled) return;
    load();
    const busy = state ? BUSY.has(state.state) : true;
    const timer = window.setInterval(load, busy ? 3000 : 60000);
    return () => window.clearInterval(timer);
  }, [enabled, load, state?.state]);
  return [state, load, setState];
}

function percent(value: number | null): string {
  return value === null ? "" : ` ${Math.round(value * 100)}%`;
}

export function aiHeadline(ai: LocalAi): string {
  if (ai.mode === "nuvem") return `Respostas por ${ai.answering_with}`;
  if (ai.mode === "documentos") return "Respostas direto dos documentos";
  switch (ai.state) {
    case "pronto": return `IA local pronta · ${ai.model}`;
    case "baixando": return `Baixando a IA local${percent(ai.progress)}`;
    case "instalando": return `Instalando a IA local${percent(ai.progress)}`;
    case "iniciando": return "Ligando a IA local";
    case "verificando": return "Procurando a IA local";
    case "sem_ollama": return "Respostas direto dos documentos";
    default: return "IA local com problema";
  }
}

export function AiRailStatus() {
  const [ai] = useLocalAi();
  if (!ai || ai.mode !== "ia_local" || ai.state === "pronto") return null;
  const busy = BUSY.has(ai.state);
  return (
    <NavLink to="/sistema" className="rail__progress ai-rail" title={ai.detail}>
      <span className="ai-rail__line">
        <span className={`ai-dot ai-dot--${busy ? "busy" : "warn"}`} aria-hidden="true" />
        {aiHeadline(ai)}
      </span>
      {(ai.state === "baixando" || ai.state === "instalando") && ai.progress !== null && (
        <span className="onboarding-bar" aria-hidden="true"><span style={{ width: `${Math.round(ai.progress * 100)}%` }} /></span>
      )}
      {!busy && <small>Tudo funciona; com a IA local as respostas ficam escritas como numa conversa.</small>}
    </NavLink>
  );
}

export function AiPanel({ admin }: { admin: boolean }) {
  const toast = useToast();
  const [ai, , setAi] = useLocalAi();
  const [busy, setBusy] = useState(false);

  async function run(action: () => Promise<LocalAi>, done: string) {
    setBusy(true);
    try {
      setAi(await action());
      toast(done);
    } catch (e) {
      toast((e as ApiError).message, "error");
    } finally {
      setBusy(false);
    }
  }

  if (!ai) return null;
  const working = BUSY.has(ai.state);
  return (
    <section className="panel ai-panel">
      <h2>Inteligência das respostas</h2>
      <p className="ai-panel__state">
        <span className={`ai-dot ai-dot--${ai.state === "pronto" || ai.mode === "nuvem" ? "ok" : working ? "busy" : "warn"}`}
          aria-hidden="true" />
        <strong>{aiHeadline(ai)}</strong>
      </p>
      <p className="panel__lead">{ai.detail}</p>
      {(ai.state === "baixando" || ai.state === "instalando") && (
        <span className="onboarding-bar ai-panel__bar" role="progressbar" aria-valuemin={0} aria-valuemax={100}
          aria-valuenow={ai.progress === null ? undefined : Math.round(ai.progress * 100)}>
          <span style={{ width: `${Math.round((ai.progress ?? 0.05) * 100)}%` }} />
        </span>
      )}
      {ai.last_error && ai.state !== "pronto" && <p className="alert" role="status">Último problema: {ai.last_error}</p>}
      {ai.mode === "ia_local" && (
        <dl className="config">
          <div><dt>Modelo em uso</dt><dd>{ai.model ?? "Nenhum (respostas direto dos documentos)"}</dd></div>
          <div><dt>Recomendado para este computador</dt><dd>{ai.recommended ?? "—"}</dd></div>
          <div><dt>Modelos instalados</dt><dd>{ai.installed.length ? ai.installed.join(", ") : "Nenhum"}</dd></div>
          <div><dt>Cuidar da IA local sozinho</dt><dd>{ai.auto ? "Ligado" : "Desligado"}</dd></div>
        </dl>
      )}
      {admin && ai.mode === "ia_local" && (
        <div className="panel__actions">
          {ai.state === "sem_ollama" && ai.can_install && (
            <button className="primary-button" disabled={busy || working}
              onClick={() => run(api.installLocalAi, "Instalando a IA local. Pode continuar usando o Nexo.")}>
              Instalar a IA local
            </button>
          )}
          {(ai.state === "erro" || (ai.state === "pronto" && ai.recommended && ai.model !== ai.recommended)) && (
            <button className="ghost-button" disabled={busy || working}
              onClick={() => run(() => api.pullLocalAi(ai.recommended ?? undefined), "Baixando o modelo recomendado.")}>
              Baixar {ai.recommended}
            </button>
          )}
          <button className="ghost-button" disabled={busy || working}
            onClick={() => run(api.checkLocalAi, "Situação da IA local atualizada.")}>
            Verificar de novo
          </button>
        </div>
      )}
      {ai.state === "sem_ollama" && !ai.can_install && (
        <p className="panel__lead">Instale o Ollama pelo site ollama.com e abra o Nexo de novo: o modelo leve é baixado sozinho.</p>
      )}
    </section>
  );
}

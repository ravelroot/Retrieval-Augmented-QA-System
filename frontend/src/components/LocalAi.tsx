import { useCallback, useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { ApiError, api, type LocalAi, type LocalAiProfile } from "../api";
import { useToast } from "./Toast";

const BUSY = new Set(["verificando", "iniciando", "instalando", "baixando"]);

const PROFILES: { value: LocalAiProfile; label: string; hint: string; done: string }[] = [
  { value: "auto", label: "Automático", hint: "Escolhe pelo computador: com 16 GB e 8 núcleos, usa o completo.",
    done: "Perfil Automático ativado." },
  { value: "leve", label: "Leve", hint: "qwen3.5:2b: respostas mais rápidas.", done: "Perfil Leve ativado." },
  { value: "completo", label: "Completo", hint: "qwen3.5:4b: mais contexto e raciocínio nas perguntas difíceis; mais lento sem placa de vídeo.",
    done: "Perfil Completo ativado. O Nexo baixa o modelo em segundo plano e continua respondendo." },
];

function upgrading(ai: LocalAi): boolean {
  return ai.state === "pronto" && ai.target !== null && ai.progress !== null;
}

export function useLocalAi(enabled = true): [LocalAi | null, () => void, (next: LocalAi) => void] {
  const [state, setState] = useState<LocalAi | null>(null);
  const load = useCallback(() => {
    api.localAi().then(setState).catch(() => undefined);
  }, []);
  useEffect(() => {
    if (!enabled) return;
    load();
    const busy = state ? BUSY.has(state.state) || upgrading(state) : true;
    const timer = window.setInterval(load, busy ? 3000 : 60000);
    return () => window.clearInterval(timer);
  }, [enabled, load, state?.state, state?.target]);
  return [state, load, setState];
}

function percent(value: number | null): string {
  return value === null ? "" : ` ${Math.round(value * 100)}%`;
}

export function aiHeadline(ai: LocalAi): string {
  if (ai.mode === "nuvem") return `Respostas por ${ai.answering_with}`;
  if (ai.mode === "documentos") return "Respostas direto dos documentos";
  switch (ai.state) {
    case "pronto": return upgrading(ai) ? `IA local pronta · ${ai.model} · baixando ${ai.target}${percent(ai.progress)}`
      : `IA local pronta · ${ai.model}`;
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
  const working = BUSY.has(ai.state) || upgrading(ai);
  const profile = PROFILES.find((p) => p.value === ai.profile) ?? PROFILES[0];

  function chooseProfile(value: LocalAiProfile, done: string) {
    run(async () => {
      await api.saveSettings({ local_ai_profile: value });
      return api.checkLocalAi();
    }, done);
  }
  return (
    <section className="panel ai-panel">
      <h2>Inteligência das respostas</h2>
      <p className="ai-panel__state">
        <span className={`ai-dot ai-dot--${ai.state === "pronto" || ai.mode === "nuvem" ? "ok" : working ? "busy" : "warn"}`}
          aria-hidden="true" />
        <strong>{aiHeadline(ai)}</strong>
      </p>
      <p className="panel__lead">{ai.detail}</p>
      {(ai.state === "baixando" || ai.state === "instalando" || upgrading(ai)) && (
        <span className="onboarding-bar ai-panel__bar" role="progressbar" aria-valuemin={0} aria-valuemax={100}
          aria-valuenow={ai.progress === null ? undefined : Math.round(ai.progress * 100)}>
          <span style={{ width: `${Math.round((ai.progress ?? 0.05) * 100)}%` }} />
        </span>
      )}
      {ai.last_error && ai.state !== "pronto" && <p className="alert" role="status">Último problema: {ai.last_error}</p>}
      {admin && ai.mode === "ia_local" && ai.provider === "auto" && (
        <div className="ai-panel__profile">
          <span id="ai-perfil">Perfil da IA local</span>
          <div className="segmented" role="tablist" aria-labelledby="ai-perfil">
            {PROFILES.map((p) => (
              <button key={p.value} type="button" role="tab" aria-selected={ai.profile === p.value} title={p.hint}
                disabled={busy} onClick={() => ai.profile !== p.value && chooseProfile(p.value, p.done)}>
                {p.label}
              </button>
            ))}
          </div>
          <small>{profile.hint}</small>
        </div>
      )}
      {ai.mode === "ia_local" && (
        <dl className="config">
          <div><dt>Modelo em uso</dt><dd>{ai.model ?? "Nenhum (respostas direto dos documentos)"}</dd></div>
          {!admin && <div><dt>Perfil da IA local</dt><dd>{profile.label}</dd></div>}
          <div><dt>Modelo do perfil</dt><dd>{ai.recommended ?? "—"}</dd></div>
          <div><dt>Raciocínio nas perguntas difíceis</dt>
            <dd>{ai.reasoning ? "Ligado quando cabe no tempo-alvo: contas, comparações e perguntas com várias partes" : ai.profile === "completo" ? "Desligado" : "Só no perfil Completo"}</dd></div>
          <div><dt>Tempo-alvo da resposta</dt><dd>{`Até ${ai.target_seconds.toLocaleString("pt-BR")} s, sempre que o computador permitir`}</dd></div>
          <div><dt>Velocidade medida</dt><dd>{ai.speed ? `${ai.speed.toLocaleString("pt-BR")} tokens por segundo` : "Medida na primeira resposta"}</dd></div>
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
          {(ai.state === "erro" || (ai.state === "pronto" && !upgrading(ai) && ai.recommended && ai.model !== ai.recommended)) && (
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

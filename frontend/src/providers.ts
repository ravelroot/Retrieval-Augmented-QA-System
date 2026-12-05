export type LlmProvider = "auto" | "ollama" | "openai" | "compativel" | "extrativo";

export interface Preset {
  id: string;
  label: string;
  hint: string;
  provider: LlmProvider;
  baseUrl?: string;
  model?: string;
  modelExample?: string;
  keyUrl?: string;
  needsKey: boolean;
  editableUrl?: boolean;
}

export const PRESETS: Preset[] = [
  { id: "auto", label: "Automática (recomendado)", hint: "O Nexo cuida de tudo: liga a IA local, baixa um modelo leve que cabe no seu computador e, enquanto isso, responde direto dos documentos. Nada sai do computador.",
    provider: "auto", model: "auto", needsKey: false },
  { id: "ollama", label: "Ollama", hint: "Você escolhe o modelo do Ollama. Sem placa de vídeo, prefira um modelo pequeno, como qwen3.5:2b ou qwen2.5:3b.",
    provider: "ollama", model: "qwen3.5:2b", needsKey: false },
  { id: "openai", label: "OpenAI", hint: "Modelos da OpenAI com uma chave de API paga.", provider: "openai", model: "gpt-4o-mini",
    keyUrl: "https://platform.openai.com/api-keys", needsKey: true },
  { id: "groq", label: "Groq", hint: "Responde em poucos segundos sem pesar no computador: o modelo roda na nuvem do Groq. Tem plano gratuito.",
    provider: "compativel", baseUrl: "https://api.groq.com/openai/v1", model: "openai/gpt-oss-20b", modelExample: "openai/gpt-oss-20b",
    keyUrl: "https://console.groq.com/keys", needsKey: true },
  { id: "openrouter", label: "OpenRouter", hint: "Um só cadastro para modelos de vários fornecedores.", provider: "compativel",
    baseUrl: "https://openrouter.ai/api/v1", modelExample: "meta-llama/llama-3.1-8b-instruct", keyUrl: "https://openrouter.ai/keys", needsKey: true },
  { id: "gemini", label: "Google Gemini", hint: "Modelos Gemini pela interface compatível com a OpenAI.", provider: "compativel",
    baseUrl: "https://generativelanguage.googleapis.com/v1beta/openai", modelExample: "gemini-3.8-flash",
    keyUrl: "https://aistudio.google.com/apikey", needsKey: true },
  { id: "lmstudio", label: "LM Studio", hint: "Modelos locais pelo servidor do LM Studio, sem chave.", provider: "compativel",
    baseUrl: "http://localhost:1234/v1", modelExample: "o nome do modelo carregado", needsKey: false, editableUrl: true },
  { id: "custom", label: "Outro compatível", hint: "Qualquer serviço com a rota /v1/chat/completions (vLLM, LocalAI, Azure…).",
    provider: "compativel", modelExample: "nome do modelo no serviço", needsKey: false, editableUrl: true },
  { id: "extrativo", label: "Sem modelo", hint: "Só para testar a instalação: mostra frases dos trechos, sem redigir.", provider: "extrativo",
    needsKey: false },
];

export function presetFor(provider: string, baseUrl: string | null | undefined): Preset {
  if (provider !== "compativel") return PRESETS.find((p) => p.provider === provider) ?? PRESETS[0];
  const url = (baseUrl ?? "").replace(/\/+$/, "");
  return PRESETS.find((p) => p.provider === "compativel" && p.baseUrl === url) ?? PRESETS.find((p) => p.id === "custom")!;
}

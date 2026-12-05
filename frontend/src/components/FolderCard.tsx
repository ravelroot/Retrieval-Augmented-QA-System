import { useEffect, useState } from "react";
import { ApiError, api, openFolder, type FolderState } from "../api";
import { useInApp } from "../desktop";
import { announceDocuments } from "../drop";
import { plural } from "../format";
import { useToast } from "./Toast";

export function FolderCard({ admin, onChange }: { admin: boolean; onChange?: () => void }) {
  const toast = useToast();
  const inApp = useInApp();
  const [folder, setFolder] = useState<FolderState | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.folder().then(setFolder).catch(() => undefined);
  }, []);

  if (!folder?.enabled) return null;

  async function scan() {
    setBusy(true);
    try {
      const out = await api.scanFolder();
      setFolder(out);
      const total = out.added.length + out.updated.length + out.removed.length;
      toast(total ? `${plural(out.added.length, "novo", "novos")}, ${plural(out.updated.length, "atualizado", "atualizados")} e `
        + `${plural(out.removed.length, "removido", "removidos")}.` : "Nada mudou na pasta.");
      if (total) {
        announceDocuments();
        onChange?.();
      }
    } catch (e) {
      toast((e as ApiError).message, "error");
    } finally {
      setBusy(false);
    }
  }

  async function open() {
    try {
      if (!(await openFolder())) toast(`Abra a pasta ${folder?.path} no Explorador de Arquivos.`);
    } catch (e) {
      toast((e as ApiError).message, "error");
    }
  }

  return (
    <section className="folder-card" aria-label="Pasta do Nexo">
      <div>
        <strong>Pasta do Nexo</strong>
        <p>
          Coloque arquivos em <code>{folder.path}</code> e pronto: em segundos eles entram na base <em>Meus documentos</em>.
          Cada subpasta vira uma base com assistente próprio. {folder.files ? `${plural(folder.files, "arquivo", "arquivos")} na pasta.` : ""}
        </p>
        {folder.error && <p className="alert" role="status">{folder.error}</p>}
      </div>
      <div className="folder-card__actions">
        {inApp && <button className="primary-button small" type="button" onClick={open}>Abrir a pasta</button>}
        {admin && <button className="ghost-button small" type="button" onClick={scan} disabled={busy}>{busy ? "Lendo…" : "Ler agora"}</button>}
      </div>
    </section>
  );
}

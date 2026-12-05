import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { ApiError, api } from "../api";
import { announceDocuments, dropTarget } from "../drop";
import { plural } from "../format";
import { useStore } from "../store";
import { useToast } from "./Toast";

function hasFiles(e: DragEvent): boolean {
  return Array.from(e.dataTransfer?.types ?? []).includes("Files");
}

export function DropUpload() {
  const toast = useToast();
  const { reloadDocuments } = useStore();
  const location = useLocation();
  const [visible, setVisible] = useState(false);
  const [sending, setSending] = useState(false);
  const depth = useRef(0);
  const extensions = useRef<string[] | null>(null);
  const route = useRef(location.pathname);
  route.current = location.pathname;

  useEffect(() => {
    api.formats().then((f) => { extensions.current = f.extensions; }).catch(() => undefined);
  }, []);

  useEffect(() => {
    const enter = (e: DragEvent) => {
      if (!hasFiles(e)) return;
      depth.current += 1;
      setVisible(true);
    };
    const leave = (e: DragEvent) => {
      if (!hasFiles(e)) return;
      depth.current = Math.max(0, depth.current - 1);
      if (depth.current === 0) setVisible(false);
    };
    const over = (e: DragEvent) => {
      if (hasFiles(e)) e.preventDefault();
    };
    const drop = (e: DragEvent) => {
      depth.current = 0;
      setVisible(false);
      if (!hasFiles(e) || e.defaultPrevented) return;
      e.preventDefault();
      const files = Array.from(e.dataTransfer?.files ?? []);
      if (files.length) void send(files);
    };
    window.addEventListener("dragenter", enter);
    window.addEventListener("dragleave", leave);
    window.addEventListener("dragover", over);
    window.addEventListener("drop", drop);
    return () => {
      window.removeEventListener("dragenter", enter);
      window.removeEventListener("dragleave", leave);
      window.removeEventListener("dragover", over);
      window.removeEventListener("drop", drop);
    };
  }, []);

  function destination(): { baseId: string | null; label: string } {
    const match = route.current.match(/^\/bases\/([^/]+)/);
    if (match) return { baseId: match[1], label: "esta base" };
    const target = dropTarget();
    if (target && route.current.startsWith("/chats")) return target;
    return { baseId: null, label: "a base principal" };
  }

  async function send(files: File[]) {
    const accepted = extensions.current;
    const usable = accepted ? files.filter((f) => accepted.includes(f.name.split(".").pop()?.toLowerCase() ?? "")) : files;
    const ignored = files.length - usable.length;
    if (!usable.length) {
      toast("Esses arquivos não são de um formato que o Nexo lê (PDF, Word, PowerPoint, Excel, EPUB, ODT, TXT, MD, CSV, JSON ou HTML).", "error");
      return;
    }
    const { baseId, label } = destination();
    setSending(true);
    let sent = 0;
    const problems: string[] = [];
    for (const file of usable) {
      try {
        if (baseId) await api.uploadToBase(baseId, [file]);
        else await api.upload([file]);
        sent += 1;
      } catch (e) {
        problems.push((e as ApiError).message);
      }
    }
    setSending(false);
    reloadDocuments();
    announceDocuments();
    if (sent) {
      toast(`${plural(sent, "arquivo enviado", "arquivos enviados")} para ${label}. Em instantes o Nexo já responde com ${sent === 1 ? "ele" : "eles"}.`);
    }
    if (problems.length) toast(problems[0] + (problems.length > 1 ? ` (e mais ${problems.length - 1})` : ""), "error");
    if (ignored) toast(`${plural(ignored, "arquivo ignorado", "arquivos ignorados")}: formato não aceito.`, "error");
  }

  if (!visible && !sending) return null;
  return (
    <div className="drop-overlay" aria-live="polite">
      <div className="drop-overlay__card">
        <strong>{sending ? "Enviando…" : "Solte os arquivos aqui"}</strong>
        <span>{sending ? "O Nexo vai ler e já responde com eles." : `Eles vão para ${destination().label} e o assistente passa a responder com eles.`}</span>
      </div>
    </div>
  );
}

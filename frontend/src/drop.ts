export interface DropTarget {
  baseId: string;
  label: string;
}

export const DOCUMENTS_EVENT = "nexo:documentos";

let current: DropTarget | null = null;

export function setDropTarget(target: DropTarget | null): void {
  current = target;
}

export function dropTarget(): DropTarget | null {
  return current;
}

export function announceDocuments(): void {
  window.dispatchEvent(new Event(DOCUMENTS_EVENT));
}

"use client";
import React from "react";
import { FormEvent, useState } from "react";
import { API, Repository } from "../lib/api";

export function UploadPanel({ onCreated }: { onCreated: (repository: Repository) => void }) {
  const [file, setFile] = useState<File>();
  const [message, setMessage] = useState("ZIP only · 10 MB max · source is never executed");
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!file) return;
    setMessage("Uploading safely…");
    const body = new FormData(); body.append("archive", file);
    const response = await fetch(`${API}/api/repositories`, { method: "POST", body });
    if (!response.ok) { setMessage((await response.json()).detail ?? "Upload failed"); return; }
    const repository = await response.json() as Repository;
    setMessage("Analysis queued. Refresh the page in a moment."); onCreated(repository);
  }
  return <form className="upload" onSubmit={submit}>
    <label htmlFor="repo">Analyze a repository snapshot</label>
    <div><input id="repo" type="file" accept=".zip,application/zip" onChange={event => setFile(event.target.files?.[0])}/><button disabled={!file}>Start analysis</button></div>
    <p aria-live="polite">{message}</p>
  </form>;
}

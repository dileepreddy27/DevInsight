"use client";
import React from "react";
import { useEffect, useState } from "react";
import { Finding, getJson, Inventory, Repository } from "../lib/api";
import { UploadPanel } from "./UploadPanel";

export function Dashboard() {
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [selected, setSelected] = useState<number>();
  const [inventory, setInventory] = useState<Inventory[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [error, setError] = useState("");
  useEffect(() => { getJson<Repository[]>("/api/repositories").then(setRepositories).catch(error => setError(error.message)); }, []);
  useEffect(() => {
    if (!selected) return;
    Promise.all([getJson<Inventory[]>(`/api/repositories/${selected}/inventory`), getJson<Finding[]>(`/api/repositories/${selected}/findings`)]).then(([nextInventory, nextFindings]) => { setInventory(nextInventory); setFindings(nextFindings); }).catch(error => setError(error.message));
  }, [selected]);
  return <main>
    <header><span className="eyebrow">STATIC REPOSITORY INTELLIGENCE</span><h1>Understand codebases<br/><em>with evidence.</em></h1><p>DevInsight maps architecture, surfaces risks, and answers repository questions with file-and-line citations—without running analyzed code.</p></header>
    <UploadPanel onCreated={repository => { setRepositories(current => [repository, ...current]); setSelected(repository.id); }}/>
    {error && <p className="error">{error}. Start the API at localhost:8000.</p>}
    <section className="workspace">
      <aside><h2>Repositories</h2>{repositories.length === 0 ? <p className="muted">Upload a ZIP to begin.</p> : repositories.map(repo => <button className={selected === repo.id ? "repo active" : "repo"} key={repo.id} onClick={() => setSelected(repo.id)}><span>{repo.name}</span><small>{repo.status}</small></button>)}</aside>
      <div className="results">
        <div className="section-heading"><div><span className="eyebrow">ANALYSIS</span><h2>Evidence ledger</h2></div><span className="guardrail">◆ Untrusted text isolated</span></div>
        {!selected && <div className="empty">Select a repository to inspect findings.</div>}
        {selected && <><div className="inventory">{inventory.map(item => <article key={item.language}><b>{item.language}</b><strong>{item.lines.toLocaleString()}</strong><span>{item.files} files · lines</span></article>)}</div>
        <div className="findings">{findings.map(finding => <article className="finding" key={finding.id}><div><span className={`severity ${finding.severity}`}>{finding.severity}</span><span className="category">{finding.category}</span></div><h3>{finding.title}</h3><p>{finding.explanation}</p>{finding.evidence.map((item, index) => <figure key={index}><figcaption>{item.path}:{item.start_line}-{item.end_line}</figcaption><pre>{item.excerpt}</pre></figure>)}<small>Confidence: {finding.confidence}</small></article>)}</div></>}
      </div>
    </section>
    <footer><b>DevInsight</b><span>Evidence before assertion · Static analysis only · Local-first</span></footer>
  </main>;
}

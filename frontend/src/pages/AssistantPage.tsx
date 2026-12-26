import React, { useState } from "react";
import { Send, Trash2 } from "lucide-react";
import { api } from "../services/api";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: any[];
}

export const AssistantPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || busy) return;
    const q = question.trim();
    setQuestion("");
    setMessages((m) => [...m, { role: "user", content: q }]);
    setBusy(true);
    try {
      const { data } = await api.post("/assistant/chat", {
        question: q,
        session_id: sessionId,
        language,
      });
      setSessionId(data.session_id);
      setMessages((m) => [
        ...m,
        { role: "assistant", content: data.answer, sources: data.sources || [] },
      ]);
    } catch {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: "Unable to query the assistant right now." },
      ]);
    } finally {
      setBusy(false);
    }
  };

  const clearSession = async () => {
    if (sessionId) await api.delete(`/assistant/history/${sessionId}`);
    setMessages([]);
    setSessionId(null);
  };

  return (
    <div className="flex h-[calc(100vh-11rem)] flex-col space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold tracking-tight">Health Record Guide</h1>
          <p className="text-sm text-[var(--muted)]">Search and ask questions across your uploaded reports in English or Hindi, with source page references.</p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value as "en" | "hi")}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-900"
          >
            <option value="en">English</option>
            <option value="hi">Hindi (हिन्दी)</option>
          </select>
          <button
            onClick={clearSession}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-rose-600 hover:bg-rose-50 dark:border-slate-700"
          >
            <Trash2 className="h-3.5 w-3.5" /> Clear
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto rounded-2xl border border-slate-200 bg-white p-5 space-y-4 dark:border-slate-800 dark:bg-slate-900">
        {messages.length === 0 ? (
          <div className="py-12 text-center text-sm text-slate-500">
            Ask e.g. &ldquo;What is my latest hemoglobin value?&rdquo; or &ldquo;Explain cholesterol&rdquo;.
          </div>
        ) : (
          messages.map((m, i) => (
            <div
              key={i}
              className={`max-w-3xl rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                m.role === "user"
                  ? "ml-auto bg-teal-600 text-white"
                  : "bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-slate-100"
              }`}
            >
              {m.content}
              {m.sources && m.sources.length > 0 && (
                <div className="mt-2 border-t border-slate-300/60 pt-2 text-[11px] opacity-80">
                  Sources:{" "}
                  {m.sources.map((s, idx) => (
                    <span key={idx} className="mr-2">
                      [{s.filename}, p.{s.page_number}]
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))
        )}
      </div>

      <form onSubmit={send} className="flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about your uploaded reports..."
          className="flex-1 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-900"
        />
        <button
          type="submit"
          disabled={busy}
          className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-60"
        >
          <Send className="h-4 w-4" /> Send
        </button>
      </form>
    </div>
  );
};

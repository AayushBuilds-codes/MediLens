import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { CheckCircle2, FileUp, Loader2 } from "lucide-react";
import { api } from "../services/api";

export const UploadPage: React.FC = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [step, setStep] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [busy, setBusy] = useState(false);

  const handleUploadAndProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setError("");
    setBusy(true);
    try {
      setStep("Uploading securely to private storage...");
      const formData = new FormData();
      formData.append("file", file);
      const { data: doc } = await api.post("/documents/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setStep("Running OpenCV preprocessing & OCR...");
      await api.post(`/documents/${doc.id}/analyze`);

      setStep("Extracting structured parameters & validating reference ranges...");
      await api.post(`/analysis/extract/${doc.id}`);

      setStep("Indexing document chunks into Neon pgvector...");
      try {
        await api.post(`/assistant/index/${doc.id}`);
      } catch {
        // Non-fatal if document had no extractable text
      }

      setStep("Complete!");
      navigate(`/analysis/${doc.id}`);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Upload or processing failed.");
      setStep("");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Upload Medical Report</h1>
        <p className="text-sm text-slate-500">
          Accepted formats: PDF, JPG, PNG (max 20 MB). Files are stored privately per account.
        </p>
      </div>

      <form
        onSubmit={handleUploadAndProcess}
        className="rounded-2xl border-2 border-dashed border-slate-300 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-900"
      >
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-teal-50 text-teal-600 dark:bg-teal-950 dark:text-teal-400">
          <FileUp className="h-6 w-6" />
        </div>
        <input
          type="file"
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="mx-auto block text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-teal-50 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-teal-700 hover:file:bg-teal-100"
        />
        {file && (
          <p className="mt-3 text-xs text-slate-500">
            Selected: <strong>{file.name}</strong> ({(file.size / 1024).toFixed(1)} KB)
          </p>
        )}

        {error && (
          <div className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
            {error}
          </div>
        )}

        {step && (
          <div className="mt-4 inline-flex items-center gap-2 rounded-lg bg-teal-50 px-3 py-2 text-xs font-medium text-teal-700 dark:bg-teal-950 dark:text-teal-300">
            {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <CheckCircle2 className="h-4 w-4" />}
            {step}
          </div>
        )}

        <div className="mt-6">
          <button
            type="submit"
            disabled={!file || busy}
            className="rounded-xl bg-teal-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-50"
          >
            {busy ? "Processing..." : "Upload & Analyze"}
          </button>
        </div>
      </form>
    </div>
  );
};

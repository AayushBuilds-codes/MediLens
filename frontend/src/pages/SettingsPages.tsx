import React from "react";
import { useNavigate } from "react-router-dom";
import { ShieldAlert } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export const ProfilePage: React.FC = () => {
  const { user } = useAuth();
  return (
    <div className="max-w-xl space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">User Profile</h1>
      <div className="rounded-2xl border border-slate-200 bg-white p-6 space-y-3 text-sm dark:border-slate-800 dark:bg-slate-900">
        <p><span className="text-slate-500">Name:</span> <strong>{user?.full_name}</strong></p>
        <p><span className="text-slate-500">Email:</span> <strong>{user?.email}</strong></p>
        <p><span className="text-slate-500">Language:</span> <strong>{user?.preferred_language === "hi" ? "Hindi" : "English"}</strong></p>
        <p><span className="text-slate-500">Member Since:</span> <strong>{user?.created_at?.slice(0, 10)}</strong></p>
      </div>
    </div>
  );
};

export const PrivacyPage: React.FC = () => {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const deleteAccount = async () => {
    if (!confirm("This permanently deletes your account, reports, OCR results, and embeddings. Continue?")) return;
    await api.delete("/auth/account");
    await logout();
    navigate("/");
  };

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Privacy &amp; Security Settings</h1>
      <div className="rounded-2xl border border-slate-200 bg-white p-6 space-y-3 text-sm dark:border-slate-800 dark:bg-slate-900">
        <p>All medical documents are stored privately per user account and are never exposed publicly.</p>
        <p>Every API and pgvector RAG query strictly filters by your authenticated user ID.</p>
        <p>Use synthetic reports during development and demonstrations.</p>
      </div>

      <div className="rounded-2xl border border-rose-200 bg-rose-50/70 p-6 dark:border-rose-900 dark:bg-rose-950/30">
        <div className="flex items-center gap-2 text-rose-700 dark:text-rose-400 font-semibold">
          <ShieldAlert className="h-5 w-5" /> Danger Zone
        </div>
        <p className="mt-2 text-sm text-rose-700/90 dark:text-rose-300">
          Permanently delete your account and cascade-remove all uploaded documents and extracted records.
        </p>
        <button
          onClick={deleteAccount}
          className="mt-4 rounded-lg bg-rose-600 px-4 py-2 text-sm font-semibold text-white hover:bg-rose-700"
        >
          Delete Account &amp; All Data
        </button>
      </div>
    </div>
  );
};

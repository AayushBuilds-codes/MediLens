import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { isFirebaseConfigured, signInWithFirebaseGoogle } from "../services/firebase";

export const GoogleSignInButton: React.FC<{ onError?: (msg: string) => void }> = ({ onError }) => {
  const { loginWithFirebase } = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);

  const handleClick = async () => {
    if (!isFirebaseConfigured) {
      onError?.("Firebase Google Sign-In is not configured yet.");
      return;
    }
    setBusy(true);
    try {
      const idToken = await signInWithFirebaseGoogle();
      await loginWithFirebase(idToken);
      navigate("/dashboard");
    } catch (err: any) {
      if (err?.code === "auth/popup-closed-by-user") {
        return;
      }
      if (err?.code === "auth/unauthorized-domain") {
        onError?.("This domain is not authorized in Firebase Console > Authentication > Settings > Authorized domains.");
        return;
      }
      onError?.(err?.response?.data?.detail || err?.message || "Google Sign-In failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <button
      type="button"
      disabled={busy}
      onClick={handleClick}
      className="flex w-full items-center justify-center gap-2.5 rounded-xl border border-[var(--border)] bg-[var(--bg)] px-4 py-2.5 text-sm font-semibold text-[var(--ink)] transition hover:border-[var(--accent)] hover:bg-[var(--surface-alt)] disabled:opacity-60"
    >
      <svg className="h-4 w-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
        <path
          fill="#4285F4"
          d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17Z"
        />
        <path
          fill="#34A853"
          d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24Z"
        />
        <path
          fill="#FBBC05"
          d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14Z"
        />
        <path
          fill="#EA4335"
          d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96Z"
        />
      </svg>
      <span>{busy ? "Connecting to Google..." : "Continue with Google"}</span>
    </button>
  );
};

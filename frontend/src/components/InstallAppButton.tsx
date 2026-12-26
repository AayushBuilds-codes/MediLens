import React, { useState } from "react";
import { Download, Smartphone, X } from "lucide-react";
import { useInstallPWA } from "../hooks/useInstallPWA";

interface InstallAppButtonProps {
  className?: string;
  label?: string;
}

export const InstallAppButton: React.FC<InstallAppButtonProps> = ({
  className = "",
  label = "Install App",
}) => {
  const { canInstall, installed, promptInstall } = useInstallPWA();
  const [showGuide, setShowGuide] = useState(false);

  if (installed) return null;

  const handleClick = async () => {
    if (canInstall) {
      await promptInstall();
      return;
    }
    setShowGuide(true);
  };

  return (
    <>
      <button type="button" onClick={handleClick} className={className}>
        <Download className="h-4 w-4 shrink-0" />
        <span>{label}</span>
      </button>

      {showGuide && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
          onClick={() => setShowGuide(false)}
        >
          <div
            className="w-full max-w-md rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-6 text-left text-[var(--ink)] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent)]">
                  <Smartphone className="h-5 w-5" />
                </span>
                <div>
                  <h3 className="font-display text-lg font-bold">Install MediLens</h3>
                  <p className="text-xs text-[var(--muted)]">Use it like a native app</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowGuide(false)}
                className="rounded-lg p-1 text-[var(--muted)] hover:bg-[var(--surface-alt)]"
                aria-label="Close install instructions"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="mt-5 space-y-3 text-sm text-[var(--muted)]">
              <div className="rounded-xl border border-[var(--border)] bg-[var(--bg)] p-3">
                <p className="font-semibold text-[var(--ink)]">Desktop (Chrome / Edge)</p>
                <p className="mt-0.5 text-xs">
                  Click the <strong>Install</strong> icon on the right side of your address bar, or open menu (⋮) → <strong>Cast, save, and share</strong> → <strong>Install MediLens</strong>.
                </p>
              </div>
              <div className="rounded-xl border border-[var(--border)] bg-[var(--bg)] p-3">
                <p className="font-semibold text-[var(--ink)]">Android (Chrome)</p>
                <p className="mt-0.5 text-xs">
                  Tap the menu (⋮) → <strong>Add to Home screen</strong> or <strong>Install app</strong>.
                </p>
              </div>
              <div className="rounded-xl border border-[var(--border)] bg-[var(--bg)] p-3">
                <p className="font-semibold text-[var(--ink)]">iPhone / iPad (Safari)</p>
                <p className="mt-0.5 text-xs">
                  Tap <strong>Share</strong> → <strong>Add to Home Screen</strong>.
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setShowGuide(false)}
              className="mt-5 w-full rounded-xl bg-[var(--accent)] py-2.5 text-sm font-semibold text-[var(--accent-fg)] hover:bg-[var(--accent-hover)]"
            >
              Got it
            </button>
          </div>
        </div>
      )}
    </>
  );
};

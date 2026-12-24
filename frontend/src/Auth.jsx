import { useState } from "react";
import App from "./App.jsx";

const styles = `
@import url("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap");
.auth-page { position: fixed; inset: 0; overflow: auto; display: flex; padding: 24px; background: #eef0f2 radial-gradient(#c4c9d0 1px, transparent 1px) 0 0 / 18px 18px; font-family: "Plus Jakarta Sans", sans-serif; text-align: left; }
.auth-card, .auth-card * { box-sizing: border-box; }
.auth-card { margin: auto; width: 100%; max-width: 440px; padding: 30px; background: #fbf6e4; color: #1f2733; border: 2px solid #1f2733; border-radius: 26px; box-shadow: 5px 6px 0 #1f2733; }
.brand { display: flex; align-items: center; gap: 14px; margin-bottom: 22px; }
.logo { display: grid; place-items: center; width: 52px; height: 52px; border-radius: 16px; background: #143a8c; color: #ff9a3d; font-size: 1.7rem; border: 2px solid #1f2733; box-shadow: 2px 3px 0 #1f2733; }
.brand h1 { margin: 0; font-size: 1.45rem; font-weight: 800; color: #1f2733; letter-spacing: 0; }
.brand p { margin: 0; font-size: 0.85rem; font-weight: 500; }
.tabs { display: flex; gap: 6px; padding: 6px; border: 2px solid #1f2733; border-radius: 16px; background: #dde1e5; }
.auth-card button { font: inherit; font-weight: 700; color: #1f2733; cursor: pointer; border: 2px solid transparent; border-radius: 12px; padding: 10px; background: none; }
.tabs button { flex: 1; }
.auth-card .tabs button[aria-pressed="true"] { background: #ff9a3d; border-color: #1f2733; box-shadow: 2px 3px 0 #1f2733; }
.auth-card label { display: block; margin: 18px 0 6px; font-size: 0.85rem; font-weight: 800; }
.auth-card input { width: 100%; font: inherit; padding: 13px 16px; background: #d4ecec; color: #1f2733; border: 2px solid #1f2733; border-radius: 14px; }
.auth-card input:focus-visible, .auth-card button:focus-visible { outline: 3px solid #0b55d9; outline-offset: 2px; }
.auth-card .submit { width: 100%; margin-top: 22px; padding: 14px; background: #0b55d9; color: #fff; border-color: #1f2733; box-shadow: 3px 4px 0 #1f2733; }
.auth-card .submit:disabled { opacity: 0.6; }
.auth-error { margin: 14px 0 0; color: #b42318; font-weight: 700; }
.logout { position: fixed; top: 12px; right: 12px; z-index: 10; font: inherit; font-weight: 700; padding: 8px 14px; cursor: pointer; background: #ff9a3d; color: #1f2733; border: 2px solid #1f2733; border-radius: 12px; }
`;

export default function Auth() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const response = await fetch(`https://ai-code-verifier-api.vercel.app/auth/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(typeof data.detail === "string" ? data.detail : "Check your email and password (8+ characters).");
        return;
      }
      localStorage.setItem("token", data.token);
      setPassword("");
      setToken(data.token);
    } catch {
      setError("Cannot reach the API. Is uvicorn running?");
    } finally {
      setBusy(false);
    }
  }

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  function switchMode(next) {
    setMode(next);
    setError("");
  }

  if (token) {
    return (
      <>
        <style>{styles}</style>
        <button className="logout" onClick={logout}>Log out</button>
        <App />
      </>
    );
  }

  return (
    <div className="auth-page">
      <style>{styles}</style>
      <form className="auth-card" onSubmit={submit}>
        <div className="brand">
          <span className="logo" aria-hidden="true">✦</span>
          <div>
            <h1>AI Code Verifier</h1>
            <p>Review, fix and test your Python</p>
          </div>
        </div>

        <div className="tabs">
          <button type="button" aria-pressed={mode === "login"} onClick={() => switchMode("login")}>Sign In</button>
          <button type="button" aria-pressed={mode === "signup"} onClick={() => switchMode("signup")}>Create Account</button>
        </div>

        <label htmlFor="email">EMAIL</label>
        <input id="email" type="email" required placeholder="you@example.com"
          value={email} onChange={(e) => setEmail(e.target.value)} />

        <label htmlFor="password">PASSWORD</label>
        <input id="password" type="password" required minLength={8} placeholder="8+ characters"
          value={password} onChange={(e) => setPassword(e.target.value)} />

        {error && <p className="auth-error" role="alert">{error}</p>}

        <button className="submit" disabled={busy}>
          {busy ? "Please wait…" : mode === "login" ? "Sign In to Workspace →" : "Create Account →"}
        </button>
      </form>
    </div>
  );
}
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

const API = "https://ai-code-verifier-api.vercel.app";

const TABS = [
  ["review", "Reviewer", "Code review"],
  ["bugs", "Bug detector", "Possible bugs"],
  ["tests", "Test generator", "Pytest cases"],
  ["fix", "Fix agent", "Suggested code"],
  ["test_output", "Sandbox tests", "Docker results"],
];

const css = `
@import url("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap");
body{margin:0;background:#f1f2f4 radial-gradient(#c9ccd3 1px,transparent 1px) 0 0/22px 22px}
#root{width:100%;max-width:none;margin:0;border:0;text-align:left;display:block}
.wrap{min-height:100vh;color:#171717;font:14px/1.6 "Plus Jakarta Sans",system-ui,sans-serif}
.top{margin:0 auto;max-width:1240px;padding:32px;box-sizing:border-box;background:#413bc4;color:#fff;border:2px solid #171717;border-radius:0 0 26px 26px;box-shadow:4px 5px 0 #171717}
.top h1{margin:0 0 6px;font-size:32px;font-weight:800;color:#fff;letter-spacing:-.5px}
.top span{color:#dddcf8;font-size:16px}
.body{max-width:1240px;margin:0 auto;padding:28px 0}
.box{background:#fff;border:2px solid #171717;border-radius:20px;box-shadow:4px 5px 0 #171717;overflow:hidden;min-width:0}
.bar{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:12px 18px;border-bottom:2px solid #171717;font-weight:800;font-size:16px}
.editor{display:flex;height:260px;margin:14px;border:2px dashed #171717;border-radius:14px;background:#f6f7f9;overflow:hidden;font:13px/20px Consolas,monospace}
.gutter{margin:0;padding:10px 12px;color:#8a8f99;text-align:right;overflow:hidden;font:inherit;background:none}
textarea{flex:1;min-width:0;border:0;resize:none;background:none;color:#171717;padding:10px;font:inherit;white-space:pre}
button{font:inherit;cursor:pointer;color:inherit}
.run{background:#ffd43b;border:2px solid #171717;border-radius:12px;box-shadow:2px 3px 0 #171717;padding:7px 20px;font-weight:800}
.run:disabled{opacity:.5;cursor:default}
.results{display:flex;flex-wrap:wrap;gap:22px;margin-top:24px;align-items:flex-start}
.checks{flex:1 1 250px}
.check{display:flex;gap:10px;width:calc(100% - 20px);margin:10px;padding:8px 12px;text-align:left;background:#fff;border:2px solid #171717;border-radius:12px;font-weight:600}
.check[aria-pressed=true]{background:#ffd43b;box-shadow:2px 3px 0 #171717}
.check:disabled{cursor:default}
.check small{display:block;color:#555b66;font-weight:400}
.dot{width:10px;height:10px;border-radius:50%;margin-top:6px;border:2px solid #9aa0aa;flex:none}
.report{flex:999 1 520px}
.out{padding:6px 20px 20px;overflow-x:auto}
.out pre{background:#f1f2f4;border:2px solid #171717;border-radius:12px;padding:12px;overflow:auto;font-size:13px}
.out code{background:#f1f2f4;color:#171717}
.out h1,.out h2,.out h3{font-size:17px;color:#171717;margin:18px 0 6px}
.out table{border-collapse:collapse}.out td,.out th{border:1px solid #171717;padding:6px 10px;vertical-align:top}
.error{color:#c92a2a;font-weight:600}
@media(max-width:1300px){.top,.body{margin-left:16px;margin-right:16px}}
`;

const colors = { PASS: "#087f5b", FAIL: "#c92a2a", "NEEDS TESTING": "#a35f00" };

export default function App() {
  const [code, setCode] = useState("def divide(a, b):\n    return a / b");
  const [result, setResult] = useState(null);
  const [tab, setTab] = useState("review");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function verify() {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`${API}/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${localStorage.getItem("token")}` },
        body: JSON.stringify({ code }),
      });
      if (!res.ok) throw new Error(`Server error ${res.status}. Check the uvicorn terminal.`);
      setResult(await res.json());
      setTab("review");
    } catch (e) {
      setError(
        e instanceof TypeError
          ? "Cannot reach the backend. Start uvicorn and try again."
          : e.message
      );
    } finally {
      setLoading(false);
    }
  }

  let text = result?.[tab] || "Nothing returned for this section.";
  // Plain code (no Markdown fence) is shown as a code block
  const isCode = tab === "test_output" || ((tab === "fix" || tab === "tests") && !text.includes("```"));

  const lines = code.split("\n").map((_, i) => i + 1).join("\n");
  const color = colors[result?.verdict] || "#171717";

  return (
    <main className="wrap">
      <style>{css}</style>
      <header className="top">
        <h1>AI Code Verifier</h1>
        <span>Review Python code, then test the suggested fix in a Docker sandbox.</span>
      </header>

      <div className="body">
        <section className="box">
          <div className="bar">
            solution.py
            <button className="run" onClick={verify} disabled={loading || !code.trim()}>
              {loading ? "Verifying…" : "Verify code"}
            </button>
          </div>
          <div className="editor">
            <pre className="gutter" aria-hidden="true">{lines}</pre>
            <textarea
              aria-label="Python code"
              spellCheck="false"
              wrap="off"
              maxLength={10000}
              value={code}
              onChange={(e) => setCode(e.target.value)}
              onScroll={(e) => (e.target.previousSibling.scrollTop = e.target.scrollTop)}
            />
          </div>
        </section>

        <div className="results" aria-live="polite">
          <section className="box checks">
            <div className="bar" style={{ color }}>
              {loading ? "Agents working…" : result ? `Verdict: ${result.verdict}` : "Not run yet"}
              {result && <small>Retries: {result.retry_count}</small>}
            </div>
            {TABS.map(([key, name, note]) => (
              <button
                key={key}
                className="check"
                disabled={!result}
                aria-pressed={!!result && tab === key}
                onClick={() => setTab(key)}
              >
                <i
                  className="dot"
                  style={result && { borderColor: key === "test_output" ? color : "#087f5b" }}
                />
                <span>
                  {name}
                  <small>{note}</small>
                </span>
              </button>
            ))}
          </section>

          <section className="box report">
            <div className="bar">{result ? TABS.find((t) => t[0] === tab)[1] : "Report"}</div>
            <div className="out">
              {error && <p className="error">{error}</p>}
              {loading && <p>This can take a minute or more.</p>}
              {!result && !loading && !error && <p>Click “Verify code” to get your reports.</p>}
              {result &&
                (isCode ? <pre>{text}</pre> : (
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
                ))}
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}

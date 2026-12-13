import { useEffect, useState } from "react";

import * as api from "./api.js";
import Chat from "./components/Chat.jsx";
import Result from "./components/Result.jsx";
import ConsentModal from "./components/ConsentModal.jsx";
import Landing from "./components/Landing.jsx";

const STORAGE_KEY = "assessment-session-id";

const remember = (id) => {
  try {
    sessionStorage.setItem(STORAGE_KEY, id);
  } catch {
    // Storage can be unavailable. The app still works without restoring.
  }
};

const forget = () => {
  try {
    sessionStorage.removeItem(STORAGE_KEY);
  } catch {
    // Nothing to do.
  }
};

const recall = () => {
  try {
    return sessionStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
};

export default function App() {
  const [screen, setScreen] = useState("loading"); // loading | landing | chat | result
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [progress, setProgress] = useState({ turns: 0, constructs_with_evidence: 0 });
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [resultData, setResultData] = useState(null);
  const [safetyMessage, setSafetyMessage] = useState("");
  // True while the assessment is paused for safety. The chat stays open so
  // the person can come back and choose to continue or stop.
  const [paused, setPaused] = useState(false);
  const [consentOpen, setConsentOpen] = useState(false);

  // Each new screen starts at the top of the page.
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [screen]);

  // After a page refresh, try to continue the same conversation.
  useEffect(() => {
    const saved = recall();
    if (!saved) {
      setScreen("landing");
      return;
    }

    api
      .getSession(saved)
      .then(async (session) => {
        setSessionId(saved);
        setMessages(session.transcript);
        setProgress((old) => ({ ...old, turns: session.turns }));
        setPaused(Boolean(session.safety_pause) && !session.finished);
        if (session.finished) {
          await showResult(saved);
        } else {
          setScreen("chat");
        }
      })
      .catch(() => {
        forget();
        setScreen("landing");
      });
  }, []);

  async function showResult(id) {
    try {
      setResultData(await api.getResult(id));
      setScreen("result");
    } catch (problem) {
      setError(problem.message);
      setScreen("chat");
    }
  }

  async function handleStart() {
    setSending(true);
    setError("");
    try {
      const session = await api.startSession();
      remember(session.session_id);
      setSessionId(session.session_id);
      setMessages([{ role: "bot", text: session.question }]);
      setProgress({ turns: 0, constructs_with_evidence: 0 });
      setConsentOpen(false);
      setScreen("chat");
    } catch (problem) {
      setError(problem.message);
    } finally {
      setSending(false);
    }
  }

  // Returns true when the answer was accepted (so the box can be cleared).
  async function handleSend(text, { silent = false } = {}) {
    setSending(true);
    setError("");
    if (!silent) setMessages((old) => [...old, { role: "user", text }]);

    try {
      const reply = await api.sendMessage(sessionId, text);
      const botText = [reply.message, reply.question].filter(Boolean).join("\n\n");

      if (botText) setMessages((old) => [...old, { role: "bot", text: botText }]);
      setProgress(reply.progress);

      if (reply.finished) {
        // Stopping during a pause ends without a score; keep the goodbye text.
        setSafetyMessage(paused ? reply.message || "" : "");
        setPaused(false);
        await showResult(sessionId);
      } else {
        setPaused(Boolean(reply.safety_pause));
      }
      return true;
    } catch (problem) {
      setError(problem.message);

      if (problem.status === 404) {
        // The conversation expired on the server. Go back to the start.
        forget();
        setSessionId(null);
        setMessages([]);
        setScreen("landing");
        return false;
      }

      // Remove the answer that was not accepted, so the person can send it again.
      if (!silent) setMessages((old) => old.slice(0, -1));
      return false;
    } finally {
      setSending(false);
    }
  }

  // While paused the engine does not accept "exit" until it has asked whether
  // to continue, so ending is done here: close the session, show no score.
  async function handleEndPaused() {
    try {
      await api.endSession(sessionId);
    } catch {
      // The session may already be gone. Nothing else to do.
    }
    forget();
    setSessionId(null);
    setPaused(false);
    setResultData({ safety_pause: true, reason: "safety_pause", result: null });
    setScreen("result");
  }

  async function handleRestart() {
    if (sessionId) {
      try {
        await api.endSession(sessionId);
      } catch {
        // The session may already be gone. Nothing else to do.
      }
    }
    forget();
    setSessionId(null);
    setMessages([]);
    setResultData(null);
    setSafetyMessage("");
    setPaused(false);
    setError("");
    setScreen("landing");
  }

  return (
    <>
      {screen === "loading" && <p className="p-10 text-center text-mist">Loading...</p>}

      {screen === "landing" && (
        <>
          <Landing
            onStart={() => {
              setError("");
              setConsentOpen(true);
            }}
          />
          {consentOpen && (
            <ConsentModal
              onAgree={handleStart}
              onClose={() => setConsentOpen(false)}
              starting={sending}
              error={error}
            />
          )}
        </>
      )}

      {screen === "chat" && (
        <Chat
          messages={messages}
          progress={progress}
          sending={sending}
          error={error}
          paused={paused}
          onSend={handleSend}
          onFinish={() => handleSend("exit", { silent: true })}
          onEndPaused={handleEndPaused}
        />
      )}

      {screen === "result" && resultData && (
        <Result data={resultData} safetyMessage={safetyMessage} onRestart={handleRestart} />
      )}
    </>
  );
}

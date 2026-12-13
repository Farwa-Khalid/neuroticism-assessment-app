import { useEffect, useState } from "react";

import * as api from "./api.js";
import Chat from "./components/Chat.jsx";
import Result from "./components/Result.jsx";
import ConsentModal from "./components/ConsentModal.jsx";
import Landing from "./components/Landing.jsx";

const STORAGE_KEY = "assessment-session-id";

// A normal turn takes a few seconds (three Gemini calls in a row).
const SLOW_NOTICE_MS = 15_000; // then tell the person it is taking longer
const REPLY_TIMEOUT_MS = 90_000; // then stop waiting for this request
// After a timeout or a dropped connection the server may still finish the
// turn, so the page checks the conversation for this long before giving up.
const CATCH_UP_FOR_MS = 180_000;
const CATCH_UP_EVERY_MS = 4_000;

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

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
  // True when the current reply is taking longer than usual.
  const [slow, setSlow] = useState(false);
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
        setProgress((old) => session.progress || { ...old, turns: session.turns });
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

  function goBackToStart() {
    forget();
    setSessionId(null);
    setMessages([]);
    setPaused(false);
    setScreen("landing");
  }

  // Show the outcome of a turn: from the reply, or from the saved
  // conversation when the reply itself was lost.
  async function applyTurn({ finished, safetyPause, closingMessage }) {
    if (finished) {
      // Stopping during a pause ends without a score; keep the goodbye text.
      setSafetyMessage(paused ? closingMessage || "" : "");
      setPaused(false);
      await showResult(sessionId);
    } else {
      setPaused(Boolean(safetyPause));
    }
  }

  // The reply did not arrive, but the server may still be working on the
  // answer. Wait until its turn count moves past turnsBefore, then show
  // the saved conversation. Returns true when the turn was found.
  async function catchUp(turnsBefore) {
    const deadline = Date.now() + CATCH_UP_FOR_MS;

    while (Date.now() < deadline) {
      await wait(CATCH_UP_EVERY_MS);

      let session;
      try {
        session = await api.getSession(sessionId);
      } catch (problem) {
        if (problem.status === 404) throw problem;
        continue; // still unreachable: try again
      }

      if (session.turns > turnsBefore) {
        const bot = session.transcript.filter((m) => m.role !== "user");
        setMessages(session.transcript);
        if (session.progress) setProgress(session.progress);
        await applyTurn({
          finished: session.finished,
          safetyPause: session.safety_pause,
          closingMessage: bot.length ? bot[bot.length - 1].text : "",
        });
        return true;
      }
    }

    return false;
  }

  // Returns true when the answer was accepted (so the box can be cleared).
  async function handleSend(text, { silent = false } = {}) {
    setSending(true);
    setError("");
    if (!silent) setMessages((old) => [...old, { role: "user", text }]);

    const turnsBefore = progress.turns;
    const slowTimer = setTimeout(() => setSlow(true), SLOW_NOTICE_MS);

    try {
      const reply = await api.sendMessage(sessionId, text, REPLY_TIMEOUT_MS);
      const botText = [reply.message, reply.question].filter(Boolean).join("\n\n");

      if (botText) setMessages((old) => [...old, { role: "bot", text: botText }]);
      setProgress(reply.progress);

      await applyTurn({
        finished: reply.finished,
        safetyPause: reply.safety_pause,
        closingMessage: reply.message,
      });
      return true;
    } catch (problem) {
      if (problem.status === 404) {
        // The conversation expired on the server. Go back to the start.
        setError(problem.message);
        goBackToStart();
        return false;
      }

      // No reply (timeout or lost connection): the answer may still be
      // processed, so wait for it instead of letting it be sent twice.
      if (problem.status === 0) {
        setSlow(true);
        try {
          if (await catchUp(turnsBefore)) return true;
        } catch (lost) {
          setError(lost.message);
          goBackToStart();
          return false;
        }
        setError(
          "No reply came back. Please check your connection and send your answer again."
        );
      } else {
        setError(problem.message);
      }

      // Remove the answer that was not accepted, so the person can send it again.
      if (!silent) setMessages((old) => old.slice(0, -1));
      return false;
    } finally {
      clearTimeout(slowTimer);
      setSlow(false);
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
          slow={slow}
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

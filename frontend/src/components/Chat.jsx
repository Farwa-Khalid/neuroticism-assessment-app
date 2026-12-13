import { useEffect, useRef, useState } from "react";

import LoopMark from "../art/LoopMark.jsx";

const MAX_LENGTH = 2000;
const TOPICS = 7;

function Thinking() {
  return (
    <svg viewBox="0 0 48 24" className="h-6 w-12" fill="none" aria-label="Thinking" role="img">
      <path
        d="M3 15C3 3 17 3 17 12C17 19 8 18 9 12C10 6 21 9 27 12S40 14 45 10"
        pathLength="1"
        className="loop-think"
        stroke="#6B5CE7"
        strokeWidth="2.4"
        strokeLinecap="round"
      />
    </svg>
  );
}

export default function Chat({ messages, progress, sending, slow, error, paused, onSend, onFinish, onEndPaused }) {
  const [text, setText] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, sending]);

  async function submit() {
    const value = text.trim();
    if (!value || sending) return;
    const ok = await onSend(value);
    // Keep the text in the box if sending failed, so nothing is lost.
    if (ok) setText("");
  }

  function onKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      submit();
    }
  }

  return (
    <div className="mx-auto flex h-[100svh] max-w-3xl flex-col px-3 py-3 sm:px-6 sm:py-6">
      <header className="flex items-center justify-between rounded-2xl bg-ink px-5 py-4 text-white">
        <div className="flex items-center gap-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-full bg-white/10">
            <LoopMark className="h-6 w-6" />
          </span>
          <div>
            <h1 className="font-display text-lg leading-tight">Conversation</h1>
            <div
              className="mt-1 flex items-center gap-1.5"
              role="img"
              aria-label={`${progress.constructs_with_evidence} of ${TOPICS} topics heard so far`}
            >
              {Array.from({ length: TOPICS }, (_, index) => (
                <span
                  key={index}
                  className={`h-1.5 w-5 rounded-full transition-colors duration-700 ${
                    index < progress.constructs_with_evidence ? "bg-marigold" : "bg-white/20"
                  }`}
                />
              ))}
              <span className="ml-1.5 text-xs text-white/60">
                {progress.constructs_with_evidence} of {TOPICS} topics heard
              </span>
            </div>
          </div>
        </div>
        <button
          type="button"
          onClick={paused ? onEndPaused : onFinish}
          disabled={sending}
          className="rounded-full border border-white/30 px-4 py-2 text-sm font-medium transition hover:bg-white hover:text-ink disabled:opacity-40"
        >
          {paused ? "End conversation" : "Finish and see summary"}
        </button>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto px-1 py-6" aria-live="polite">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`pop flex items-end gap-2.5 ${message.role === "user" ? "justify-end" : "justify-start"}`}
          >
            {message.role !== "user" && (
              <span className="mb-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white shadow-sm">
                <LoopMark className="h-5 w-5" />
              </span>
            )}
            <div
              className={
                message.role === "user"
                  ? "max-w-[82%] whitespace-pre-wrap rounded-3xl rounded-br-md bg-ink px-5 py-3 text-white"
                  : "max-w-[82%] whitespace-pre-wrap rounded-3xl rounded-bl-md bg-white px-5 py-3 text-ink shadow-sm"
              }
            >
              {message.text}
            </div>
          </div>
        ))}

        {sending && (
          <div className="pop flex items-end gap-2.5">
            <span className="mb-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white shadow-sm">
              <LoopMark className="h-5 w-5" />
            </span>
            <div className="rounded-3xl rounded-bl-md bg-white px-5 py-3 shadow-sm">
              <Thinking />
              {slow && (
                <p className="mt-1 max-w-xs text-sm text-mist" role="status">
                  This is taking longer than usual. Please keep this page open.
                </p>
              )}
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {paused && (
        <div role="status" className="mb-3 rounded-2xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          <p className="font-medium">The assessment is paused.</p>
          <p className="mt-1">
            Please reach out to someone you trust or one of the services above. You can
            write here whenever you are ready; after a short break you will be asked
            whether to continue or stop. You can also end the conversation now.
          </p>
        </div>
      )}

      {error && (
        <p role="alert" className="px-2 pb-2 text-sm text-red-700">
          {error}
        </p>
      )}

      <div className="rounded-3xl bg-white p-3 shadow-[0_20px_50px_-25px_rgba(14,42,59,0.45)]">
        <div className="flex items-end gap-3">
          <textarea
            value={text}
            onChange={(event) => setText(event.target.value)}
            onKeyDown={onKeyDown}
            maxLength={MAX_LENGTH}
            rows={2}
            disabled={sending}
            aria-label="Your answer"
            placeholder="Type your answer here"
            className="flex-1 resize-none rounded-2xl border-0 bg-transparent p-3 text-ink placeholder:text-mist/60 focus:outline-none disabled:opacity-60"
          />
          <button
            type="button"
            onClick={submit}
            disabled={sending || !text.trim()}
            aria-label="Send answer"
            className="mb-1 flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-marigold text-ink transition enabled:hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:bg-ink/10 disabled:text-ink/30"
          >
            <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M5 12h14M13 6l6 6-6 6" />
            </svg>
          </button>
        </div>
        <p className="px-3 pb-1 text-xs text-mist">
          Enter to send, Shift and Enter for a new line. {text.length} of {MAX_LENGTH} characters.
        </p>
      </div>
    </div>
  );
}

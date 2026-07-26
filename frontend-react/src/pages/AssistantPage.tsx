import "../styles/assistant.css";

import {
  Bot,
  Mic,
  Send,
  Sparkles,
  UserRound,
} from "lucide-react";

import {
  useMemo,
  useRef,
  useState,
} from "react";

import type { KeyboardEvent } from "react";

import {
  askCrimora,
} from "../services/api";

type Message = {
  role: "user" | "assistant";
  content: string;
};

const suggestions = [
  "Show everything related to FIR IND-CRIME-0000103",
  "Show risk alerts for FIR IND-CRIME-0000103",
  "Show the criminal network for FIR IND-CRIME-0000103",
  "Predict crime in Bengaluru for the next year",
];

export default function AssistantPage() {
  const sessionId = useMemo(
    () => `react-session-${Date.now()}`,
    [],
  );

  const [messages, setMessages] =
    useState<Message[]>([]);

  const [question, setQuestion] =
    useState("");

  const [language, setLanguage] =
    useState<"en" | "kn">("en");

  const [loading, setLoading] =
    useState(false);

  const messageEndRef =
    useRef<HTMLDivElement | null>(null);

  async function sendMessage(
    textOverride?: string,
  ) {
    const text = (
      textOverride || question
    ).trim();

    if (!text || loading) {
      return;
    }

    setMessages((current) => [
      ...current,
      {
        role: "user",
        content: text,
      },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await askCrimora({
        question: text,
        language,
        session_id: sessionId,
      });

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content:
            response?.answer
            || "No answer was returned.",
        },
      ]);
    } catch (requestError: unknown) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : "Unable to connect to Crimora AI.";

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: message,
        },
      ]);
    } finally {
      setLoading(false);

      setTimeout(() => {
        messageEndRef.current?.scrollIntoView({
          behavior: "smooth",
        });
      }, 100);
    }
  }

  function handleKeyDown(
    event: KeyboardEvent<HTMLTextAreaElement>,
  ) {
    if (
      event.key === "Enter"
      && !event.shiftKey
    ) {
      event.preventDefault();
      void sendMessage();
    }
  }

  function startVoiceInput() {
    const SpeechRecognition =
      (window as any).SpeechRecognition
      || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert(
        "Voice recognition is not supported in this browser.",
      );
      return;
    }

    const recognition =
      new SpeechRecognition();

    recognition.lang =
      language === "kn"
        ? "kn-IN"
        : "en-IN";

    recognition.interimResults = false;

    recognition.onresult = (
      event: any,
    ) => {
      setQuestion(
        event.results[0][0].transcript,
      );
    };

    recognition.onerror = () => {
      alert(
        "Voice recognition failed. Please try again.",
      );
    };

    recognition.start();
  }

  return (
    <section className="assistant-page">
      <div className="assistant-page-header">
        <div>
          <span>
            Conversational crime intelligence
          </span>

          <h2>
            Crimora AI Assistant
          </h2>

          <p>
            Ask natural-language questions about FIRs,
            victims, evidence, offenders, risk alerts,
            criminal networks and crime forecasts.
          </p>
        </div>

        <select
          value={language}
          onChange={(event) =>
            setLanguage(
              event.target.value as "en" | "kn",
            )
          }
        >
          <option value="en">
            English
          </option>

          <option value="kn">
            ಕನ್ನಡ
          </option>
        </select>
      </div>

      <div className="assistant-workspace">
        <aside className="assistant-side-panel">
          <div className="assistant-side-card">
            <div className="assistant-side-icon">
              <Sparkles size={20} />
            </div>

            <h3>
              Suggested Questions
            </h3>

            <p>
              Use one of these investigation prompts
              or enter your own question.
            </p>
          </div>

          <div className="assistant-suggestion-list">
            {suggestions.map((suggestion) => (
              <button
                key={suggestion}
                type="button"
                onClick={() =>
                  void sendMessage(
                    suggestion,
                  )
                }
              >
                {suggestion}
              </button>
            ))}
          </div>
        </aside>

        <div className="assistant-chat-card">
          <div className="assistant-chat-topbar">
            <div className="assistant-avatar">
              <Bot size={20} />
            </div>

            <div>
              <strong>
                Crimora AI
              </strong>

              <span>
                Connected to crime intelligence records
              </span>
            </div>

            <div className="assistant-live-status">
              <span />
              Online
            </div>
          </div>

          <div className="assistant-message-list">
            {!messages.length && (
              <div className="assistant-welcome">
                <div className="assistant-welcome-icon">
                  <Bot size={38} />
                </div>

                <h3>
                  How can Crimora assist your investigation?
                </h3>

                <p>
                  Answers are grounded in records available
                  through your Crimora backend.
                </p>
              </div>
            )}

            {messages.map(
              (
                message,
                index,
              ) => (
                <div
                  key={`${message.role}-${index}`}
                  className={
                    `assistant-message ${message.role}`
                  }
                >
                  <div className="assistant-message-avatar">
                    {message.role === "user"
                      ? (
                        <UserRound size={18} />
                      )
                      : (
                        <Bot size={18} />
                      )}
                  </div>

                  <div className="assistant-message-content">
                    {message.content}
                  </div>
                </div>
              ),
            )}

            {loading && (
              <div className="assistant-message assistant">
                <div className="assistant-message-avatar">
                  <Bot size={18} />
                </div>

                <div className="assistant-message-content">
                  Analysing linked crime intelligence...
                </div>
              </div>
            )}

            <div ref={messageEndRef} />
          </div>

          <div className="assistant-composer">
            <button
              type="button"
              onClick={startVoiceInput}
              title="Voice input"
            >
              <Mic size={19} />
            </button>

            <textarea
              value={question}
              onChange={(event) =>
                setQuestion(
                  event.target.value,
                )
              }
              onKeyDown={handleKeyDown}
              placeholder="Ask Crimora AI..."
              disabled={loading}
            />

            <button
              type="button"
              className="assistant-send-button"
              onClick={() =>
                void sendMessage()
              }
              disabled={loading}
              title="Send"
            >
              <Send size={19} />
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
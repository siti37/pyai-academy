import React, { useState } from "react";
import { CheckCircle2, HelpCircle, XCircle } from "lucide-react";
import type { QuizTask } from "../types";
import { MarkdownBlock } from "./MarkdownBlock";

const KIND_LABELS: Record<QuizTask["quiz_kind"], string> = {
  choice: "Выбор ответа",
  predict: "Прогноз результата",
  bugfix: "Поиск ошибки в коде",
};

interface QuizPanelProps {
  task: QuizTask;
  savedChoice: number | undefined;
  solved: boolean;
  onAnswer: (choiceIndex: number, isCorrect: boolean) => void;
}

export const QuizPanel: React.FC<QuizPanelProps> = ({
  task,
  savedChoice,
  solved,
  onAnswer,
}) => {
  const [selected, setSelected] = useState<number | null>(
    savedChoice !== undefined ? savedChoice : null
  );
  const [submitted, setSubmitted] = useState<boolean>(savedChoice !== undefined);

  const handleSubmit = () => {
    if (selected === null) return;
    setSubmitted(true);
    onAnswer(selected, selected === task.correct_index);
  };

  const isCorrect = submitted && selected === task.correct_index;

  return (
    <div className="card" data-testid="quiz-panel">
      <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
        <span className="badge badge-purple">
          <HelpCircle size={14} /> Quiz (20%) · {KIND_LABELS[task.quiz_kind]}
        </span>
        {solved && (
          <span className="badge badge-emerald">
            <CheckCircle2 size={14} /> Верно отвечено
          </span>
        )}
      </div>

      <h3 style={{ margin: "6px 0 10px", fontSize: "1.08rem" }}>
        <MarkdownBlock text={task.question} />
      </h3>

      {task.code_snippet && (
        <pre className="code-block">
          <code>{task.code_snippet.trim()}</code>
        </pre>
      )}

      <div style={{ marginTop: 12 }}>
        {task.options.map((opt, idx) => {
          let cls = "quiz-option";
          if (submitted) {
            if (idx === task.correct_index) cls += " correct";
            else if (idx === selected) cls += " wrong";
          } else if (idx === selected) {
            cls += " selected";
          }
          return (
            <button
              key={idx}
              className={cls}
              onClick={() => {
                setSelected(idx);
                setSubmitted(false);
              }}
              data-testid={`quiz-opt-${idx}`}
            >
              <strong className="mono">{String.fromCharCode(65 + idx)}.</strong>
              <span>
                <MarkdownBlock text={opt} />
              </span>
            </button>
          );
        })}
      </div>

      <div style={{ display: "flex", gap: 10, marginTop: 12 }}>
        <button
          className="btn btn-primary"
          disabled={selected === null}
          onClick={handleSubmit}
          data-testid="quiz-submit"
        >
          Проверить ответ
        </button>
      </div>

      {submitted && (
        <div
          className="output-panel"
          style={{ marginTop: 14 }}
          data-testid="quiz-feedback"
        >
          <div className={`output-header ${isCorrect ? "pass" : "fail"}`}>
            <span style={{ display: "inline-flex", alignItems: "center", gap: 7 }}>
              {isCorrect ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
              {isCorrect ? "Верно! Отличное понимание." : "Неверно — изучите разбор ниже и попробуйте снова."}
            </span>
          </div>
          <div className="output-body">
            <MarkdownBlock text={task.explanation} />
          </div>
        </div>
      )}
    </div>
  );
};

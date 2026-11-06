import { useState } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

type Question = {
  question: string;
  expected_topics?: string[];
  difficulty?: string;
  category?: string;
  reason?: string;
};

type Evaluation = {
  technical_score?: number;
  relevance_score?: number;
  completeness_score?: number;
  communication_score?: number;
  overall_score?: number;
  is_correct?: boolean;
  strengths?: string[];
  improvements?: string[];
  feedback?: string;
};

type InterviewAnswer = {
  question_index: number;
  question: Question;
  answer: string;
  evaluation: Evaluation;
};

type Report = {
  overall_score?: number;
  technical_score?: number;
  communication_score?: number;
  problem_solving_score?: number;
  strengths?: string[];
  weaknesses?: string[];
  skill_gaps?: string[];
  recommendation?: string;
  summary?: string;
};

function App() {
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState("");

  const [candidate, setCandidate] =
    useState<Record<string, unknown> | null>(null);

  const [job, setJob] =
    useState<Record<string, unknown> | null>(null);

  const [match, setMatch] =
    useState<Record<string, unknown> | null>(null);

  const [interview, setInterview] = useState<{
    questions: Question[];
    [key: string]: unknown;
  } | null>(null);

  const [sessionId, setSessionId] = useState("");

  const [currentQuestion, setCurrentQuestion] =
    useState<Question | null>(null);

  const [currentQuestionIndex, setCurrentQuestionIndex] =
    useState(0);

  const [answer, setAnswer] = useState("");

  const [answers, setAnswers] =
    useState<InterviewAnswer[]>([]);

  const [lastEvaluation, setLastEvaluation] =
    useState<Evaluation | null>(null);

  const [report, setReport] =
    useState<Report | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [step, setStep] = useState(1);

  const clearMessages = () => {
    setError("");
    setSuccess("");
  };

  const handleError = (err: unknown) => {
    console.error(err);

    if (err instanceof Error) {
      setError(err.message);
    } else {
      setError("Something went wrong.");
    }
  };

  const renderValue = (value: unknown): string => {
    if (value === null || value === undefined) {
      return "-";
    }

    if (
      typeof value === "string" ||
      typeof value === "number" ||
      typeof value === "boolean"
    ) {
      return String(value);
    }

    try {
      return JSON.stringify(value, null, 2);
    } catch {
      return String(value);
    }
  };

  // =====================================================
  // STEP 1 - ANALYZE RESUME + JD
  // =====================================================

  const analyzeResumeAndJob = async () => {
    clearMessages();

    if (!resumeFile) {
      setError("Please upload a PDF resume.");
      return;
    }

    if (resumeFile.type !== "application/pdf") {
      setError("Only PDF resume files are allowed.");
      return;
    }

    if (!jobDescription.trim()) {
      setError("Please enter the job description.");
      return;
    }

    try {
      setLoading(true);

      const formData = new FormData();

      formData.append("resume", resumeFile);
      formData.append(
        "job_description",
        jobDescription.trim()
      );

      const response = await fetch(
        `${API_URL}/hiring/analyze`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Candidate analysis failed. Status: ${response.status}`
        );
      }

      const candidateResult =
        data?.candidate || null;

      const jobResult =
        data?.job || null;

      const matchResult =
        data?.match || null;

      const interviewResult =
        data?.interview || null;

      if (!candidateResult) {
        throw new Error(
          "Backend did not return candidate data."
        );
      }

      if (!jobResult) {
        throw new Error(
          "Backend did not return job data."
        );
      }

      setCandidate(candidateResult);
      setJob(jobResult);
      setMatch(matchResult);

      if (
        interviewResult &&
        Array.isArray(interviewResult.questions)
      ) {
        setInterview(interviewResult);
      } else {
        setInterview(null);
      }

      setStep(2);

      setSuccess(
        "Resume and job description analyzed successfully."
      );
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // STEP 2 - MATCH
  // =====================================================

  const analyzeMatch = async () => {
    clearMessages();

    if (!candidate || !job) {
      setError("Candidate and job data are required.");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        `${API_URL}/match/analyze`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            resume: candidate,
            job_description: job,
          }),
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Candidate matching failed. Status: ${response.status}`
        );
      }

      setMatch(data?.match || data);

      setStep(3);

      setSuccess(
        "Candidate matching completed successfully."
      );
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // STEP 3 - INTERVIEW PREPARATION
  // =====================================================

  const generateInterview = async () => {
    clearMessages();

    if (!candidate || !job || !match) {
      setError(
        "Candidate, job and match data are required."
      );
      return;
    }

    try {
      setLoading(true);

      if (
        interview &&
        Array.isArray(interview.questions) &&
        interview.questions.length > 0
      ) {
        setStep(4);

        setSuccess(
          "Interview questions are ready."
        );

        return;
      }

      if (!resumeFile) {
        throw new Error(
          "Resume file is missing. Please restart the assessment."
        );
      }

      const formData = new FormData();

      formData.append("resume", resumeFile);
      formData.append(
        "job_description",
        jobDescription.trim()
      );

      const response = await fetch(
        `${API_URL}/hiring/analyze`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Interview generation failed. Status: ${response.status}`
        );
      }

      const generatedInterview =
        data?.interview || null;

      if (
        !generatedInterview ||
        !Array.isArray(
          generatedInterview.questions
        )
      ) {
        throw new Error(
          "Backend did not return valid interview questions."
        );
      }

      setInterview(generatedInterview);
      setStep(4);

      setSuccess(
        "Interview questions generated successfully."
      );
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // STEP 4 - START INTERVIEW
  // =====================================================

  const startInterview = async () => {
    clearMessages();

    if (
      !candidate ||
      !job ||
      !match ||
      !interview
    ) {
      setError(
        "Interview preparation data is incomplete."
      );
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        `${API_URL}/interview/start`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            candidate,
            job,
            match,
            interview,
          }),
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Could not start interview. Status: ${response.status}`
        );
      }

      if (!data?.session_id) {
        throw new Error(
          "Backend did not return an interview session."
        );
      }

      if (!data?.question) {
        throw new Error(
          "Backend did not return the first interview question."
        );
      }

      setSessionId(data.session_id);

      setCurrentQuestion(data.question);

      setCurrentQuestionIndex(
        data.question_index ?? 0
      );

      setAnswer("");
      setAnswers([]);
      setLastEvaluation(null);

      setStep(5);

      setSuccess("Interview started.");
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // STEP 5 - SUBMIT ANSWER
  // =====================================================

  const submitAnswer = async () => {
    clearMessages();

    if (!sessionId) {
      setError("Interview session is missing.");
      return;
    }

    if (!currentQuestion) {
      setError("Current question is missing.");
      return;
    }

    if (!answer.trim()) {
      setError("Please enter your answer.");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        `${API_URL}/interview/answer`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            session_id: sessionId,
            question_index:
              currentQuestionIndex,
            answer: answer.trim(),
          }),
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Could not submit answer. Status: ${response.status}`
        );
      }

      const newAnswer: InterviewAnswer = {
        question_index:
          data?.question_index ??
          currentQuestionIndex,

        question: currentQuestion,

        answer: answer.trim(),

        evaluation:
          data?.evaluation || {},
      };

      setAnswers((previous) => [
        ...previous,
        newAnswer,
      ]);

      setLastEvaluation(
        data?.evaluation || {}
      );

      setAnswer("");

      if (data?.next_question) {
        setCurrentQuestion(
          data.next_question
        );

        setCurrentQuestionIndex(
          (data?.question_index ??
            currentQuestionIndex) + 1
        );

        setSuccess(
          "Answer evaluated. Next question ready."
        );
      } else {
        setCurrentQuestion(null);
        setStep(6);

        setSuccess(
          "Interview completed successfully."
        );
      }
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // STEP 6 - FINAL REPORT
  // =====================================================

  const generateReport = async () => {
    clearMessages();

    if (!sessionId) {
      setError("Interview session is missing.");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        `${API_URL}/interview/report?session_id=${encodeURIComponent(
          sessionId
        )}`,
        {
          method: "POST",
        }
      );

      const data = await response
        .json()
        .catch(() => null);

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            `Could not generate final report. Status: ${response.status}`
        );
      }

      setReport(
        data?.report || data
      );

      setStep(7);

      setSuccess(
        "Final interview report generated successfully."
      );
    } catch (err) {
      handleError(err);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // RESTART
  // =====================================================

  const restart = () => {
    setResumeFile(null);
    setJobDescription("");

    setCandidate(null);
    setJob(null);
    setMatch(null);
    setInterview(null);

    setSessionId("");

    setCurrentQuestion(null);
    setCurrentQuestionIndex(0);

    setAnswer("");
    setAnswers([]);
    setLastEvaluation(null);
    setReport(null);

    setError("");
    setSuccess("");

    setStep(1);
  };

  // =====================================================
  // SCORE HELPER
  // =====================================================

  const scoreClass = (score?: number) => {
    if (score === undefined) return "score-neutral";
    if (score >= 8) return "score-good";
    if (score >= 6) return "score-average";
    return "score-low";
  };

  // =====================================================
  // UI
  // =====================================================

  return (
    <div className="app">

      {/* HEADER */}

      <header className="header">

        <div className="brand">

          <div className="brand-icon">
            AI
          </div>

          <div>
            <h1>AI Hiring Copilot</h1>

            <p>
              Intelligent candidate screening & interview
            </p>
          </div>

        </div>

        <div className="status">
          <span className="status-dot"></span>
          AI System Online
        </div>

      </header>


      {/* PROGRESS */}

      <div className="progress-container">

        {[
          "Analyze",
          "Match",
          "Interview",
          "Start",
          "Questions",
          "Report",
        ].map((item, index) => {

          const itemStep = index + 1;

          return (
            <div
              className={`progress-item ${
                step > itemStep
                  ? "completed"
                  : step === itemStep
                  ? "active"
                  : ""
              }`}
              key={item}
            >

              <div className="progress-circle">
                {step > itemStep
                  ? "✓"
                  : itemStep}
              </div>

              <span>{item}</span>

            </div>
          );
        })}

      </div>


      <main className="main">

        {/* MESSAGES */}

        {error && (
          <div className="message error">
            <strong>Error:</strong>{" "}
            {error}
          </div>
        )}

        {success && (
          <div className="message success">
            {success}
          </div>
        )}


        {/* =================================================
            STEP 1
        ================================================= */}

        {step === 1 && (

          <section className="card">

            <div className="section-header">

              <div>
                <span className="eyebrow">
                  STEP 01
                </span>

                <h2>
                  Analyze Candidate
                </h2>

                <p>
                  Upload the candidate resume
                  and enter the target job
                  description.
                </p>
              </div>

              <div className="big-icon">
                📄
              </div>

            </div>


            <div className="two-column">

              <div className="field">

                <label>
                  Candidate Resume
                </label>

                <div className="upload-box">

                  <input
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={(e) => {

                      const file =
                        e.target.files?.[0] ||
                        null;

                      if (!file) {
                        setResumeFile(null);
                        return;
                      }

                      if (
                        file.type !==
                        "application/pdf"
                      ) {

                        setResumeFile(null);

                        setError(
                          "Only PDF resume files are allowed."
                        );

                        e.target.value = "";

                        return;
                      }

                      setResumeFile(file);

                      setError("");

                      setSuccess(
                        `Resume selected: ${file.name}`
                      );
                    }}
                  />

                </div>


                {resumeFile && (

                  <div className="file-selected">

                    <strong>
                      Selected Resume
                    </strong>

                    <span>
                      {resumeFile.name}
                    </span>

                  </div>

                )}

                <small>
                  Upload the candidate resume
                  in PDF format.
                </small>

              </div>


              <div className="field">

                <label>
                  Job Description
                </label>

                <textarea
                  value={jobDescription}
                  onChange={(e) =>
                    setJobDescription(
                      e.target.value
                    )
                  }
                  placeholder="Paste job description here..."
                  rows={16}
                />

                <small>
                  Include required skills,
                  responsibilities and
                  qualifications.
                </small>

              </div>

            </div>


            {resumeFile && (

              <div className="summary-card">

                <div className="summary-icon">
                  📎
                </div>

                <div>

                  <h3>
                    Resume Ready
                  </h3>

                  <p>
                    {resumeFile.name}
                  </p>

                </div>

              </div>

            )}


            <div className="action-row">

              <button
                className="primary-button"
                onClick={
                  analyzeResumeAndJob
                }
                disabled={loading}
              >
                {loading
                  ? "Analyzing..."
                  : "Analyze Resume & JD →"}
              </button>

            </div>

          </section>

        )}


        {/* =================================================
            STEP 2
        ================================================= */}

        {step === 2 && (

          <section className="card">

            <span className="eyebrow">
              STEP 02
            </span>

            <h2>
              Candidate Matching
            </h2>

            <p className="description">
              Compare the candidate profile
              against the job requirements.
            </p>


            <div className="summary-card">

              <div className="summary-icon">
                🎯
              </div>

              <div>

                <h3>
                  Ready for AI Matching
                </h3>

                <p>
                  Resume and job description
                  have been analyzed.
                </p>

              </div>

            </div>


            {candidate && (

              <div className="data-preview">

                <h3>
                  Candidate Data
                </h3>

                <pre>
                  {JSON.stringify(
                    candidate,
                    null,
                    2
                  )}
                </pre>

              </div>

            )}


            <div className="action-row">

              <button
                className="secondary-button"
                onClick={() =>
                  setStep(1)
                }
              >
                ← Back
              </button>

              <button
                className="primary-button"
                onClick={
                  analyzeMatch
                }
                disabled={loading}
              >
                {loading
                  ? "Matching..."
                  : "Analyze Match →"}
              </button>

            </div>

          </section>

        )}


        {/* =================================================
            STEP 3
        ================================================= */}

        {step === 3 && (

          <section className="card">

            <span className="eyebrow">
              STEP 03
            </span>

            <h2>
              Candidate Match Result
            </h2>

            <p className="description">
              AI has compared the candidate
              against the job requirements.
            </p>


            {match && (

              <div className="match-result">

                {Object.entries(match).map(
                  ([key, value]) => (

                    <div
                      className="result-row"
                      key={key}
                    >

                      <div className="result-key">
                        {key.replace(
                          /_/g,
                          " "
                        )}
                      </div>

                      <div className="result-value">

                        {Array.isArray(value)
                          ? value.join(", ")
                          : renderValue(value)}

                      </div>

                    </div>

                  )
                )}

              </div>

            )}


            <div className="action-row">

              <button
                className="secondary-button"
                onClick={() =>
                  setStep(2)
                }
              >
                ← Back
              </button>

              <button
                className="primary-button"
                onClick={
                  generateInterview
                }
                disabled={loading}
              >
                {loading
                  ? "Preparing..."
                  : "Generate Interview →"}
              </button>

            </div>

          </section>

        )}


        {/* =================================================
            STEP 4
        ================================================= */}

        {step === 4 && (

          <section className="card">

            <span className="eyebrow">
              STEP 04
            </span>

            <h2>
              Interview Preparation
            </h2>

            <p className="description">
              Review the AI-generated interview
              before starting.
            </p>


            {interview && (

              <>

                <div className="interview-overview">

                  <div className="overview-box">
                    <span>
                      Questions
                    </span>

                    <strong>
                      {interview.questions?.length ||
                        0}
                    </strong>
                  </div>

                  <div className="overview-box">
                    <span>
                      Type
                    </span>

                    <strong>
                      AI Interview
                    </strong>
                  </div>

                  <div className="overview-box">
                    <span>
                      Status
                    </span>

                    <strong>
                      Ready
                    </strong>
                  </div>

                </div>


                <div className="question-list">

                  {(
                    interview.questions ||
                    []
                  ).map(
                    (question, index) => (

                      <div
                        className="question-preview"
                        key={index}
                      >

                        <div className="question-number">
                          {index + 1}
                        </div>

                        <div>

                          <div className="question-meta">

                            <span>
                              {question.category ||
                                "Technical"}
                            </span>

                            <span>
                              {question.difficulty ||
                                "Medium"}
                            </span>

                          </div>

                          <h3>
                            {question.question}
                          </h3>

                          <div>

                            {(
                              question.expected_topics ||
                              []
                            ).map((topic) => (

                              <span
                                className="tag"
                                key={topic}
                              >
                                {topic}
                              </span>

                            ))}

                          </div>

                        </div>

                      </div>

                    )
                  )}

                </div>

              </>

            )}


            <div className="action-row">

              <button
                className="secondary-button"
                onClick={() =>
                  setStep(3)
                }
              >
                ← Back
              </button>

              <button
                className="primary-button"
                onClick={
                  startInterview
                }
                disabled={loading}
              >
                {loading
                  ? "Starting..."
                  : "Start Interview →"}
              </button>

            </div>

          </section>

        )}


        {/* =================================================
            STEP 5
        ================================================= */}

        {step === 5 && (

          <section className="card interview-card">

            <div className="interview-top">

              <div>

                <span className="eyebrow">
                  LIVE INTERVIEW
                </span>

                <h2>
                  Technical Interview
                </h2>

              </div>

              <div className="question-counter">
                Question{" "}
                {currentQuestionIndex + 1}
              </div>

            </div>


            {currentQuestion && (

              <>

                <div className="question-box">

                  <div className="question-label">
                    Question
                  </div>

                  <h2>
                    {currentQuestion.question}
                  </h2>

                </div>


                <div className="topics">

                  <strong>
                    Expected topics:
                  </strong>

                  {(
                    currentQuestion.expected_topics ||
                    []
                  ).map((topic) => (

                    <span
                      className="tag"
                      key={topic}
                    >
                      {topic}
                    </span>

                  ))}

                </div>


                <div className="field">

                  <label>
                    Your Answer
                  </label>

                  <textarea
                    className="answer-box"
                    value={answer}
                    onChange={(e) =>
                      setAnswer(
                        e.target.value
                      )
                    }
                    placeholder="Type your answer here..."
                    rows={10}
                  />

                </div>


                {lastEvaluation && (

                  <div className="evaluation">

                    <h3>
                      Previous Evaluation
                    </h3>

                    <div className="evaluation-grid">

                      {[
                        [
                          "Technical",
                          lastEvaluation.technical_score,
                        ],
                        [
                          "Relevance",
                          lastEvaluation.relevance_score,
                        ],
                        [
                          "Completeness",
                          lastEvaluation.completeness_score,
                        ],
                        [
                          "Communication",
                          lastEvaluation.communication_score,
                        ],
                      ].map(
                        ([label, score]) => (

                          <div
                            className={`mini-score ${
                              scoreClass(
                                score as number
                              )
                            }`}
                            key={label as string}
                          >

                            <span>
                              {label}
                            </span>

                            <strong>
                              {score ?? "-"}
                            </strong>

                            <small>
                              / 10
                            </small>

                          </div>

                        )
                      )}

                    </div>


                    {lastEvaluation.feedback && (

                      <div className="feedback-box">

                        <strong>
                          AI Feedback
                        </strong>

                        <p>
                          {
                            lastEvaluation.feedback
                          }
                        </p>

                      </div>

                    )}

                  </div>

                )}


                <div className="action-row">

                  <div className="interview-info">

                    <span>
                      ● Interview in progress
                    </span>

                    <small>
                      Question{" "}
                      {currentQuestionIndex + 1}
                    </small>

                  </div>

                  <button
                    className="primary-button"
                    onClick={
                      submitAnswer
                    }
                    disabled={loading}
                  >
                    {loading
                      ? "Evaluating..."
                      : "Submit Answer →"}
                  </button>

                </div>

              </>

            )}

          </section>

        )}


        {/* =================================================
            STEP 6
        ================================================= */}

        {step === 6 && (

          <section className="card centered">

            <div className="completion-icon">
              ✓
            </div>

            <span className="eyebrow">
              INTERVIEW COMPLETE
            </span>

            <h2>
              Interview Completed
            </h2>

            <p className="description">
              All interview questions have
              been answered and evaluated.
            </p>


            <div className="completion-stats">

              <div>
                <strong>
                  {answers.length}
                </strong>

                <span>
                  Questions Answered
                </span>
              </div>

              <div>
                <strong>
                  AI
                </strong>

                <span>
                  Evaluation
                </span>
              </div>

              <div>
                <strong>
                  ✓
                </strong>

                <span>
                  Completed
                </span>
              </div>

            </div>


            <div className="action-row">

              <button
                className="secondary-button"
                onClick={restart}
              >
                Restart
              </button>

              <button
                className="primary-button large"
                onClick={
                  generateReport
                }
                disabled={loading}
              >
                {loading
                  ? "Generating Report..."
                  : "Generate Final Report →"}
              </button>

            </div>

          </section>

        )}


        {/* =================================================
            STEP 7 - PROFESSIONAL REPORT
        ================================================= */}

        {step === 7 && report && (

          <section className="report-page">

            {/* REPORT HEADER */}

            <div className="report-top">

              <div>

                <span className="eyebrow">
                  FINAL AI ASSESSMENT
                </span>

                <h2>
                  Candidate Interview Report
                </h2>

                <p>
                  AI-powered evaluation based on
                  the candidate profile, job
                  requirements and interview
                  performance.
                </p>

              </div>

              <div className="report-badge">
                AI
              </div>

            </div>


            {/* SCORE OVERVIEW */}

            <div className="score-overview">

              <div className="overall-score-card">

                <span>
                  Overall Score
                </span>

                <div className="big-score">

                  {report.overall_score ?? 0}

                  <small>
                    /10
                  </small>

                </div>

                <div className="score-bar">

                  <div
                    style={{
                      width: `${Math.min(
                        (report.overall_score || 0) *
                          10,
                        100
                      )}%`,
                    }}
                  />

                </div>

              </div>


              <div className="score-grid">

                <div className="score-box">

                  <span>
                    Technical
                  </span>

                  <strong>
                    {report.technical_score ??
                      "-"}
                  </strong>

                  <small>/10</small>

                </div>


                <div className="score-box">

                  <span>
                    Communication
                  </span>

                  <strong>
                    {report.communication_score ??
                      "-"}
                  </strong>

                  <small>/10</small>

                </div>


                <div className="score-box">

                  <span>
                    Problem Solving
                  </span>

                  <strong>
                    {report.problem_solving_score ??
                      "-"}
                  </strong>

                  <small>/10</small>

                </div>

              </div>

            </div>


            {/* RECOMMENDATION */}

            <div className="recommendation-card">

              <div>

                <span>
                  Hiring Recommendation
                </span>

                <h3>
                  {report.recommendation ||
                    "Not specified"}
                </h3>

              </div>

              <div className="recommendation-icon">
                💼
              </div>

            </div>


            {/* SUMMARY */}

            {report.summary && (

              <div className="report-card">

                <div className="report-card-title">
                  <span>01</span>
                  <h3>Executive Summary</h3>
                </div>

                <p>
                  {report.summary}
                </p>

              </div>

            )}


            {/* STRENGTHS / WEAKNESSES */}

            <div className="report-two-column">

              {report.strengths &&
                report.strengths.length > 0 && (

                <div className="report-card">

                  <div className="report-card-title">
                    <span>02</span>
                    <h3>Strengths</h3>
                  </div>

                  <ul className="report-list">

                    {report.strengths.map(
                      (item, index) => (

                        <li key={index}>
                          <span>✓</span>
                          {item}
                        </li>

                      )
                    )}

                  </ul>

                </div>

              )}


              {report.weaknesses &&
                report.weaknesses.length > 0 && (

                <div className="report-card">

                  <div className="report-card-title">
                    <span>03</span>
                    <h3>Areas of Concern</h3>
                  </div>

                  <ul className="report-list">

                    {report.weaknesses.map(
                      (item, index) => (

                        <li key={index}>
                          <span>!</span>
                          {item}
                        </li>

                      )
                    )}

                  </ul>

                </div>

              )}

            </div>


            {/* SKILL GAPS */}

            {report.skill_gaps &&
              report.skill_gaps.length > 0 && (

              <div className="report-card">

                <div className="report-card-title">
                  <span>04</span>
                  <h3>Skill Gaps</h3>
                </div>

                <div className="skill-gap-list">

                  {report.skill_gaps.map(
                    (skill, index) => (

                      <div
                        className="skill-gap"
                        key={index}
                      >
                        <span>
                          {skill}
                        </span>
                      </div>

                    )
                  )}

                </div>

              </div>

            )}


            {/* QUESTION PERFORMANCE */}

            {answers.length > 0 && (

              <div className="report-card">

                <div className="report-card-title">
                  <span>05</span>
                  <h3>
                    Interview Performance
                  </h3>
                </div>


                <div className="performance-list">

                  {answers.map(
                    (item, index) => (

                      <div
                        className="performance-item"
                        key={index}
                      >

                        <div className="performance-number">
                          {index + 1}
                        </div>

                        <div className="performance-content">

                          <h4>
                            {item.question.question}
                          </h4>

                          <p>
                            {item.evaluation.feedback ||
                              "Evaluation completed."}
                          </p>

                        </div>

                        <div
                          className={`performance-score ${
                            scoreClass(
                              item.evaluation
                                .overall_score
                            )
                          }`}
                        >
                          {item.evaluation
                            .overall_score ??
                            "-"}
                          <small>
                            /10
                          </small>
                        </div>

                      </div>

                    )
                  )}

                </div>

              </div>

            )}


            {/* ACTIONS */}

            <div className="final-actions">

              <button
                className="secondary-button"
                onClick={restart}
              >
                Start New Assessment
              </button>

            </div>

          </section>

        )}

      </main>


      {/* FOOTER */}

      <footer>

        <span>
          AI Hiring Copilot
        </span>

        <span>
          Resume • Matching • Interview • Evaluation
        </span>

      </footer>

    </div>
  );
}

export default App;
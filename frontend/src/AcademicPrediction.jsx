import { useState, useEffect, useCallback } from "react";
import {
  predictAcademicPerformance,
  savePredictionHistory,
  getPredictionHistory,
} from "./api";
import "./AcademicPrediction.css";

const initialForm = {
  age: 18,
  sex: "F",
  subject: "Mathematics",
  studytime: 2,
  failures: 0,
  absences: 2,
  traveltime: 1,
  Medu: 3,
  Fedu: 3,
  health: 4,
  schoolsup: "no",
  famsup: "yes",
  internet: "yes",
  higher: "yes",
};

function AcademicPrediction({ studentId }) {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");
  const [saveMessage, setSaveMessage] = useState("");

  const loadHistory = useCallback(async () => {
    if (!studentId) return;

    setHistoryLoading(true);
    setHistoryError("");

    try {
      const response = await getPredictionHistory(studentId);
      setHistory(response.history || []);
    } catch (err) {
      setHistoryError(
        err.message || "Unable to load prediction history."
      );
    } finally {
      setHistoryLoading(false);
    }
  }, [studentId]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((previous) => ({
      ...previous,
      [name]: [
        "age",
        "studytime",
        "failures",
        "absences",
        "traveltime",
        "Medu",
        "Fedu",
        "health",
      ].includes(name)
        ? Number(value)
        : value,
    }));
  };

  const handlePredict = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");
    setSaveMessage("");
    setResult(null);

    try {
      const response = await predictAcademicPerformance(form);
      const prediction = response.prediction;

      setResult(prediction);

      if (!studentId) {
        setSaveMessage(
          "Prediction generated, but student ID was not available. History was not saved."
        );
        return;
      }

      try {
        await savePredictionHistory(studentId, {
          subject: form.subject,
          predicted_score: prediction.predicted_score,
          scale: prediction.scale,
          model_name: prediction.model,
        });

        setSaveMessage("Prediction saved to your history successfully.");
        await loadHistory();
      } catch (saveError) {
        setSaveMessage(
          saveError.message || "Prediction generated, but saving failed."
        );
      }
    } catch (err) {
      setError(err.message || "Unable to generate prediction.");
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateValue) => {
    if (!dateValue) return "Date unavailable";

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
      return "Date unavailable";
    }

    return date.toLocaleString();
  };

  return (
    <div className="twin-prediction">
      <div className="twin-prediction-heading">
        <h2>Academic Performance Prediction</h2>
        <p>
          Use the machine learning model to estimate an academic score
          based on the supplied student information.
        </p>
      </div>

      <form onSubmit={handlePredict}>
        <div className="twin-prediction-grid">
          <div className="twin-prediction-field">
            <label>Age</label>
            <input
              type="number"
              name="age"
              min="15"
              max="25"
              value={form.age}
              onChange={handleChange}
              required
            />
          </div>

          <div className="twin-prediction-field">
            <label>Gender</label>
            <select
              name="sex"
              value={form.sex}
              onChange={handleChange}
            >
              <option value="F">Female</option>
              <option value="M">Male</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Subject</label>
            <select
              name="subject"
              value={form.subject}
              onChange={handleChange}
            >
              <option value="Mathematics">Mathematics</option>
              <option value="Portuguese">Portuguese</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Weekly Study Time</label>
            <select
              name="studytime"
              value={form.studytime}
              onChange={handleChange}
            >
              <option value={1}>Less than 2 hours</option>
              <option value={2}>2–5 hours</option>
              <option value={3}>5–10 hours</option>
              <option value={4}>More than 10 hours</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Previous Failures</label>
            <input
              type="number"
              name="failures"
              min="0"
              value={form.failures}
              onChange={handleChange}
            />
          </div>

          <div className="twin-prediction-field">
            <label>Absences</label>
            <input
              type="number"
              name="absences"
              min="0"
              value={form.absences}
              onChange={handleChange}
            />
          </div>

          <div className="twin-prediction-field">
            <label>Travel Time</label>
            <select
              name="traveltime"
              value={form.traveltime}
              onChange={handleChange}
            >
              <option value={1}>Less than 15 minutes</option>
              <option value={2}>15–30 minutes</option>
              <option value={3}>30–60 minutes</option>
              <option value={4}>More than 60 minutes</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Mother's Education (0–4)</label>
            <input
              type="number"
              name="Medu"
              min="0"
              max="4"
              value={form.Medu}
              onChange={handleChange}
            />
          </div>

          <div className="twin-prediction-field">
            <label>Father's Education (0–4)</label>
            <input
              type="number"
              name="Fedu"
              min="0"
              max="4"
              value={form.Fedu}
              onChange={handleChange}
            />
          </div>

          <div className="twin-prediction-field">
            <label>Health (1–5)</label>
            <input
              type="number"
              name="health"
              min="1"
              max="5"
              value={form.health}
              onChange={handleChange}
            />
          </div>

          <div className="twin-prediction-field">
            <label>Extra School Support</label>
            <select
              name="schoolsup"
              value={form.schoolsup}
              onChange={handleChange}
            >
              <option value="yes">Yes</option>
              <option value="no">No</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Family Support</label>
            <select
              name="famsup"
              value={form.famsup}
              onChange={handleChange}
            >
              <option value="yes">Yes</option>
              <option value="no">No</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Internet Access</label>
            <select
              name="internet"
              value={form.internet}
              onChange={handleChange}
            >
              <option value="yes">Yes</option>
              <option value="no">No</option>
            </select>
          </div>

          <div className="twin-prediction-field">
            <label>Wants Higher Education</label>
            <select
              name="higher"
              value={form.higher}
              onChange={handleChange}
            >
              <option value="yes">Yes</option>
              <option value="no">No</option>
            </select>
          </div>
        </div>

        <p className="twin-prediction-note">
          Other model inputs use the backend schema defaults. Review
          these assumptions when interpreting the prediction.
        </p>

        <button
          type="submit"
          className="twin-predict-button"
          disabled={loading}
        >
          {loading ? "Predicting..." : "Predict Academic Score"}
        </button>
      </form>

      {error && (
        <div className="twin-prediction-error">
          {error}
        </div>
      )}

      {result && (
        <div className="twin-prediction-result">
          <p>Predicted Academic Score</p>

          <h2>
            {result.predicted_score}
            <span> / {result.scale.split("-")[1]}</span>
          </h2>

          <p>Model: {result.model}</p>
        </div>
      )}

      {saveMessage && (
        <div className="twin-prediction-note">
          {saveMessage}
        </div>
      )}

      {/* PREDICTION HISTORY */}
      <div className="twin-prediction-history">
        <div className="twin-history-heading">
          <div>
            <h2>Prediction History</h2>
            <p>Previously generated academic predictions.</p>
          </div>

          <button
            type="button"
            className="twin-history-refresh"
            onClick={loadHistory}
            disabled={historyLoading || !studentId}
          >
            {historyLoading ? "Loading..." : "Refresh"}
          </button>
        </div>

        {historyError && (
          <div className="twin-prediction-error">
            {historyError}
          </div>
        )}

        {!studentId && (
          <p className="twin-history-empty">
            Student ID is unavailable. History cannot be loaded yet.
          </p>
        )}

        {studentId && historyLoading && history.length === 0 && (
          <p className="twin-history-empty">
            Loading prediction history...
          </p>
        )}

        {studentId && !historyLoading && history.length === 0 && !historyError && (
          <p className="twin-history-empty">
            No predictions saved yet. Generate your first prediction
            to see it here.
          </p>
        )}

        {history.length > 0 && (
          <div className="twin-history-table-wrapper">
            <table className="twin-history-table">
              <thead>
                <tr>
                  <th>Subject</th>
                  <th>Predicted Score</th>
                  <th>Model</th>
                  <th>Date</th>
                </tr>
              </thead>

              <tbody>
                {history.map((item) => (
                  <tr key={item.prediction_id}>
                    <td>{item.subject || "General"}</td>
                    <td>
                      <strong>
                        {item.predicted_score} /{" "}
                        {item.scale?.split("-")[1] || "20"}
                      </strong>
                    </td>
                    <td>{item.model_name}</td>
                    <td>{formatDate(item.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default AcademicPrediction;
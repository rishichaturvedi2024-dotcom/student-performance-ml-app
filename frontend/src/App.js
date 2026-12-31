import { useState } from "react";
import "./App.css";

const API_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:5000";

const CHOICES = [
  { name: "gender", label: "Gender", options: ["female", "male"] },
  {
    name: "parental level of education",
    label: "Parents' education",
    options: [
      "some high school",
      "high school",
      "some college",
      "associate's degree",
      "bachelor's degree",
      "master's degree",
    ],
  },
  { name: "lunch", label: "Lunch", options: ["standard", "free/reduced"] },
  { name: "test preparation course", label: "Test preparation course", options: ["completed", "none"] },
];
const SCORES = [
  { name: "reading score", label: "Reading score" },
  { name: "writing score", label: "Writing score" },
];
const EMPTY = Object.fromEntries([...CHOICES, ...SCORES].map((f) => [f.name, ""]));

const idFor = (name) => name.replace(/\s/g, "-");
const capitalise = (text) => text[0].toUpperCase() + text.slice(1);

export default function App() {
  const [form, setForm] = useState(EMPTY);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = ({ target }) => {
    setForm({ ...form, [target.name]: target.value });
    setResult(null); // the old prediction no longer matches the form
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    const body = { ...form };
    SCORES.forEach(({ name }) => (body[name] = Number(form[name])));

    try {
      const response = await fetch(`${API_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await response.json();
      if (response.ok) setResult(data);
      else setError(Object.entries(data.errors).map(([field, text]) => `${capitalise(field)}: ${text}`).join(". "));
    } catch {
      setError("Can't reach the prediction server. Check that the backend is running, then try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="card">
      <h1>Math score predictor</h1>
      <p className="intro">Estimate a student's math score from their other results and background.</p>

      <form onSubmit={handleSubmit}>
        {CHOICES.map(({ name, label, options }) => (
          <div className="field" key={name}>
            <label htmlFor={idFor(name)}>{label}</label>
            <select id={idFor(name)} name={name} value={form[name]} onChange={handleChange} required>
              <option value="" disabled>
                Select
              </option>
              {options.map((option) => (
                <option key={option} value={option}>
                  {capitalise(option)}
                </option>
              ))}
            </select>
          </div>
        ))}
        {SCORES.map(({ name, label }) => (
          <div className="field" key={name}>
            <label htmlFor={idFor(name)}>{label} (0–100)</label>
            <input
              id={idFor(name)}
              name={name}
              type="number"
              inputMode="numeric"
              min="0"
              max="100"
              value={form[name]}
              onChange={handleChange}
              required
            />
          </div>
        ))}
        <button type="submit" disabled={loading}>
          {loading ? "Predicting…" : "Predict math score"}
        </button>
      </form>

      <div aria-live="polite">
        {error && <p className="error">{error}</p>}
        {result && (
          <section className="result">
            <h2>Predicted math score</h2>
            <p className="score">
              {Math.round(result.predicted_math_score)}
              <span> / 100</span>
            </p>
            <div className="bar">
              <div style={{ width: `${result.predicted_math_score}%` }} />
            </div>
            <p className="note">Predictions are off by about {Math.round(result.typical_error)} marks on average.</p>
          </section>
        )}
      </div>
    </main>
  );
}

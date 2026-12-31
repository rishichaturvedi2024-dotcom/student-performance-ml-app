import { fireEvent, render, screen } from "@testing-library/react";
import App from "./App";

function fillAndSubmit() {
  const values = {
    Gender: "female",
    "Parents' education": "high school",
    Lunch: "standard",
    "Test preparation course": "none",
    "Reading score (0–100)": "72",
    "Writing score (0–100)": "74",
  };
  Object.entries(values).forEach(([label, value]) => {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  });
  fireEvent.click(screen.getByRole("button", { name: "Predict math score" }));
}

const reply = (ok, data) => jest.fn(() => Promise.resolve({ ok, json: () => Promise.resolve(data) }));

test("sends the form and shows the prediction with its error", async () => {
  global.fetch = reply(true, { predicted_math_score: 68.4, typical_error: 4.2 });
  render(<App />);
  fillAndSubmit();
  expect(await screen.findByText("68")).toBeInTheDocument();
  expect(screen.getByText(/off by about 4 marks/)).toBeInTheDocument();
  expect(JSON.parse(global.fetch.mock.calls[0][1].body)["reading score"]).toBe(72);
});

test("shows which field the server rejected", async () => {
  global.fetch = reply(false, { errors: { "reading score": "Enter a number from 0 to 100" } });
  render(<App />);
  fillAndSubmit();
  expect(await screen.findByText("Reading score: Enter a number from 0 to 100")).toBeInTheDocument();
});

test("explains when the server is unreachable", async () => {
  global.fetch = jest.fn(() => Promise.reject(new Error("offline")));
  render(<App />);
  fillAndSubmit();
  expect(await screen.findByText(/Can't reach the prediction server/)).toBeInTheDocument();
});

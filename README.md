# Student Performance Predictor

A web app that estimates a student's math score from their reading and writing scores, parents' education, lunch type and test preparation. Python, scikit-learn and Flask on the backend, React on the frontend.

![The form with a prediction](docs/screenshot.png)

## Results

Models were compared on 800 students with 5-fold cross-validation, repeated three times. The best one was then tested once on 200 students it had never seen.

| Model | R² | RMSE | MAE |
|---|---|---|---|
| Always guess the mean | 0.007 | 15.02 | 11.96 |
| **Linear Regression** | **0.853** | **5.72** | **4.58** |
| Random Forest | 0.829 | 6.16 | 4.97 |
| *Linear Regression, held-out test* | *0.882* | *5.37* | *4.23* |

The simpler model wins: the relationship is close to linear, so the forest's flexibility only adds variance.

## Design decisions

- **Race/ethnicity is not used.** It is in the dataset, but leaving it out raises the average error by only about 0.2 marks, which does not justify predicting a student's score from it.
- **One-hot encoding, not label encoding.** Label encoding would tell a linear model that "some college" is a larger number than "high school" for alphabetical reasons.
- **Preprocessing is inside the pipeline**, so it is fitted on training folds only and is identical in training and in the API.
- **The app shows its typical error** next to every prediction.

## Limitations

- Most of the accuracy comes from the reading and writing scores. Using background alone, R² drops to about 0.22, so this is not an early-warning system.
- The dataset has 1,000 rows and is a common teaching dataset. Do not use this model for decisions about real students.

## Run it

Backend (Python 3.11+):

```bash
cd backend
pip install -r requirements.txt
python train_model.py    # prints the comparison and saves the model
python app.py            # http://127.0.0.1:5000
```

Frontend (Node 18+), in a second terminal:

```bash
cd frontend
npm install
npm start                # http://localhost:3000
```

## API

`POST /predict`

```json
{
  "gender": "female",
  "parental level of education": "bachelor's degree",
  "lunch": "standard",
  "test preparation course": "none",
  "reading score": 72,
  "writing score": 74
}
```

returns the predicted score and the model's average error. Invalid input returns status 400 with a message for each field. `GET /metrics` returns the comparison above.

## Tests

```bash
cd backend && pip install -r requirements-dev.txt && python -m pytest
cd frontend && npm test
```

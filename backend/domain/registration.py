from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import mean_absolute_error

FEATURES = ("span_mm", "curvature", "pressure", "tilt")


def vectors(rows):
    return [[item[name] for name in FEATURES] for item in rows]


def solve(rows, reference):
    train, holdout = rows[:-6], rows[-6:]
    observed = lambda data: [[item["drift_x"], item["drift_y"]] for item in data]
    model = PLSRegression(n_components=3)
    model.fit(vectors(train), observed(train))
    mae = mean_absolute_error(observed(holdout), model.predict(vectors(holdout)), multioutput="raw_values")
    model.fit(vectors(rows), observed(rows))
    dx, dy = model.predict(vectors([reference]))[0]
    return round(-float(dx), 4), round(-float(dy), 4), [round(float(v), 5) for v in mae]

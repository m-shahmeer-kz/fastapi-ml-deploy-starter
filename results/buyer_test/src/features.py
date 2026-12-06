import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class NetCapital(BaseEstimator, TransformerMixin):
    """capital.gain - capital.loss, log-scaled (sign kept)."""
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X = X.copy()
        net = X["capital.gain"] - X["capital.loss"]
        X["net_capital"] = np.sign(net) * np.log1p(np.abs(net))
        return X.drop(columns=["capital.gain", "capital.loss"])

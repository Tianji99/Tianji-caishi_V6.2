# backend/app/engines/ml_backtest_engine.py
# ============================================================
# ML Backtest Engine v6.3 — Per-Ticker Model Training
#
# Pipeline:
# 1. Load 5yr OHLCV + cosmic features dari historical energy logs
# 2. Build feature matrix (36 features × N days)
# 3. Build target labels (BUY/HOLD/SELL berdasarkan 5d forward return)
# 4. Walk-forward validation (train on past, test on future)
# 5. Train RandomForest + XGBoost ensemble
# 6. SHAP analysis untuk feature importance
# 7. Simpan model ke disk untuk inference
#
# Model disimpan di: /tmp/tianji_ml_models/{symbol}.pkl
# ============================================================

import logging
import pickle
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

MODEL_DIR = Path("/tmp/tianji_ml_models")
MODEL_DIR.mkdir(exist_ok=True)


class MLBacktestEngine:
    """
    Per-ticker ML model untuk mempelajari pola:
    "Kombinasi fitur kosmik + teknikal apa yang historis profitable?"

    Model per ticker karena BBRI (Metal/Banking) dan GOTO (Wood/Tech)
    bereaksi BERBEDA terhadap kondisi kosmik yang sama.
    """

    def __init__(self):
        self._models: Dict[str, object] = {}
        self._model_meta: Dict[str, Dict] = {}

    def train(
        self,
        symbol: str,
        features_list: List[Dict],      # list of feature dicts (from MLFeatureBuilder)
        labels: List[int],              # list of -1/0/+1 labels
        dates: List[str],               # date strings for walk-forward split
        n_estimators: int = 100,
        walk_forward_splits: int = 3,
    ) -> Dict:
        """
        Train per-ticker model dengan walk-forward validation.

        Args:
            symbol: Ticker symbol (e.g. "BBRI")
            features_list: List of feature dicts
            labels: Target labels [-1, 0, 1]
            dates: ISO date strings untuk ordering
            n_estimators: Number of trees in ensemble
            walk_forward_splits: Number of WF validation splits

        Returns:
            Training results dengan metrics per split
        """
        try:
            from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
            from sklearn.preprocessing import StandardScaler
            from sklearn.metrics import accuracy_score, classification_report
            import numpy as np
        except ImportError:
            return self._stub_train_result(symbol, len(features_list))

        if len(features_list) < 50:
            return {"error": f"Tidak cukup data untuk {symbol}: {len(features_list)} rows (min 50)"}

        # Convert to numpy arrays
        from .ml_feature_builder import FEATURE_NAMES
        X = np.array([[f.get(name, 0.0) for name in FEATURE_NAMES] for f in features_list])
        y = np.array(labels)

        # Walk-forward validation
        n = len(X)
        split_size = n // (walk_forward_splits + 1)
        wf_results = []

        for i in range(walk_forward_splits):
            train_end = split_size * (i + 2)
            test_start = train_end
            test_end = min(train_end + split_size, n)

            if test_end <= test_start:
                break

            X_train, y_train = X[:train_end], y[:train_end]
            X_test,  y_test  = X[test_start:test_end], y[test_start:test_end]

            # Scale
            scaler = StandardScaler()
            X_train_s = scaler.fit_transform(X_train)
            X_test_s  = scaler.transform(X_test)

            # RandomForest
            rf = RandomForestClassifier(
                n_estimators=n_estimators, max_depth=6,
                class_weight="balanced", random_state=42, n_jobs=-1
            )
            rf.fit(X_train_s, y_train)

            # GBM
            gbm = GradientBoostingClassifier(
                n_estimators=n_estimators, max_depth=4,
                learning_rate=0.05, random_state=42
            )
            gbm.fit(X_train_s, y_train)

            # Ensemble prediction (majority vote)
            rf_pred  = rf.predict(X_test_s)
            gbm_pred = gbm.predict(X_test_s)
            ensemble_pred = np.where(rf_pred == gbm_pred, rf_pred, 0)

            # Metrics
            acc = accuracy_score(y_test, ensemble_pred)

            # Win rate: accuracy on BUY signals only
            buy_mask = ensemble_pred == 1
            buy_win_rate = (
                accuracy_score(y_test[buy_mask], ensemble_pred[buy_mask])
                if buy_mask.sum() > 0 else 0.0
            )

            wf_results.append({
                "split": i + 1,
                "train_samples": len(X_train),
                "test_samples": len(X_test),
                "accuracy": round(float(acc), 3),
                "buy_win_rate": round(float(buy_win_rate), 3),
                "buy_signals": int(buy_mask.sum()),
            })

        # Final model: train on ALL data
        scaler_final = StandardScaler()
        X_final = scaler_final.fit_transform(X)

        rf_final = RandomForestClassifier(
            n_estimators=n_estimators, max_depth=6,
            class_weight="balanced", random_state=42, n_jobs=-1
        )
        rf_final.fit(X_final, y)

        gbm_final = GradientBoostingClassifier(
            n_estimators=n_estimators, max_depth=4,
            learning_rate=0.05, random_state=42
        )
        gbm_final.fit(X_final, y)

        # Feature importance (from RF)
        importance = dict(zip(FEATURE_NAMES, rf_final.feature_importances_.tolist()))
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]

        # Save model
        model_data = {
            "symbol": symbol,
            "rf": rf_final,
            "gbm": gbm_final,
            "scaler": scaler_final,
            "feature_names": FEATURE_NAMES,
            "trained_at": datetime.now().isoformat(),
            "n_samples": len(X),
            "top_features": top_features,
        }
        model_path = MODEL_DIR / f"{symbol}.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(model_data, f)

        self._models[symbol] = model_data
        avg_acc = sum(r["accuracy"] for r in wf_results) / len(wf_results) if wf_results else 0
        avg_win = sum(r["buy_win_rate"] for r in wf_results) / len(wf_results) if wf_results else 0

        result = {
            "symbol": symbol,
            "status": "success",
            "total_samples": len(X),
            "walk_forward_results": wf_results,
            "avg_accuracy": round(avg_acc, 3),
            "avg_buy_win_rate": round(avg_win, 3),
            "top_cosmic_features": [f for f, _ in top_features if f in ["energy_score","veto_active","qimen_gate_quality","fib_zone","location_score","useful_god_alignment"]],
            "model_path": str(model_path),
            "trained_at": model_data["trained_at"],
        }

        # Save metadata
        meta_path = MODEL_DIR / f"{symbol}_meta.json"
        with open(meta_path, "w") as f:
            json.dump({k: v for k, v in result.items() if k != "walk_forward_results"}, f, indent=2)

        logger.info(f"Model trained for {symbol}: acc={avg_acc:.3f}, buy_wr={avg_win:.3f}")
        return result

    def predict(
        self,
        symbol: str,
        features: Dict,
        threshold: float = 0.45,
    ) -> Dict:
        """
        Real-time inference: prediksi signal untuk feature vector saat ini.

        Returns:
            prediction dict dengan signal (-1/0/1), confidence, probabilities
        """
        model_data = self._load_model(symbol)
        if model_data is None:
            return {"signal": 0, "confidence": 0.0, "available": False, "reason": "Model belum ditraining"}

        try:
            from .ml_feature_builder import FEATURE_NAMES
            import numpy as np

            X = np.array([[features.get(name, 0.0) for name in FEATURE_NAMES]])
            X_scaled = model_data["scaler"].transform(X)

            rf_proba  = model_data["rf"].predict_proba(X_scaled)[0]
            gbm_proba = model_data["gbm"].predict_proba(X_scaled)[0]

            # Average probabilities
            classes = model_data["rf"].classes_
            avg_proba = (rf_proba + gbm_proba) / 2

            proba_dict = dict(zip(classes.tolist(), avg_proba.tolist()))
            buy_prob   = proba_dict.get(1, 0.0)
            sell_prob  = proba_dict.get(-1, 0.0)
            hold_prob  = proba_dict.get(0, 0.5)

            # Determine signal
            if buy_prob >= threshold:
                signal = 1
                confidence = round(buy_prob * 100)
            elif sell_prob >= threshold:
                signal = -1
                confidence = round(sell_prob * 100)
            else:
                signal = 0
                confidence = round(hold_prob * 100)

            return {
                "signal": signal,
                "signal_label": {1: "BUY", 0: "HOLD", -1: "SELL"}[signal],
                "confidence": confidence,
                "buy_probability": round(float(buy_prob) * 100, 1),
                "sell_probability": round(float(sell_prob) * 100, 1),
                "hold_probability": round(float(hold_prob) * 100, 1),
                "available": True,
                "model_age_days": self._model_age_days(symbol),
            }
        except Exception as e:
            logger.error(f"ML predict error for {symbol}: {e}")
            return {"signal": 0, "confidence": 0.0, "available": False, "reason": str(e)}

    def get_model_info(self, symbol: str) -> Dict:
        """Info tentang model yang sudah ditraining."""
        meta_path = MODEL_DIR / f"{symbol}_meta.json"
        if meta_path.exists():
            with open(meta_path) as f:
                return json.load(f)
        return {"symbol": symbol, "status": "not_trained"}

    def list_available_models(self) -> List[str]:
        return [p.stem for p in MODEL_DIR.glob("*.pkl")]

    # ── Private ───────────────────────────────────────────────

    def _load_model(self, symbol: str) -> Optional[Dict]:
        if symbol in self._models:
            return self._models[symbol]
        model_path = MODEL_DIR / f"{symbol}.pkl"
        if not model_path.exists():
            return None
        try:
            with open(model_path, "rb") as f:
                model_data = pickle.load(f)
            self._models[symbol] = model_data
            return model_data
        except Exception as e:
            logger.error(f"Model load error for {symbol}: {e}")
            return None

    def _model_age_days(self, symbol: str) -> int:
        meta_path = MODEL_DIR / f"{symbol}_meta.json"
        if not meta_path.exists():
            return 999
        try:
            with open(meta_path) as f:
                meta = json.load(f)
            trained_at = datetime.fromisoformat(meta.get("trained_at", "2000-01-01"))
            return (datetime.now() - trained_at).days
        except Exception:
            return 999

    def _stub_train_result(self, symbol: str, n_samples: int) -> Dict:
        """Fallback jika scikit-learn tidak ter-install."""
        return {
            "symbol": symbol,
            "status": "stub",
            "message": "scikit-learn tidak ter-install. Install: pip install scikit-learn xgboost shap",
            "total_samples": n_samples,
        }

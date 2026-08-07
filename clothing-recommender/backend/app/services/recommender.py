"""
services/recommender.py
"""
from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone
from typing import List, Optional

import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity

from app.supabase_client import supabase

logger = logging.getLogger(__name__)

INTERACTION_WEIGHTS = {
    "purchase":  4.0,
    "rating_hi": 3.0,
    "rating_lo": -1.0,
    "wishlist":  2.0,
    "click":     1.5,
    "view":      1.0,
}
RECENCY_HALF_LIFE_DAYS = 7.0
PRICE_BINS = [0, 30, 60, 100, 200, 500, float("inf")]
PRICE_LABELS = ["budget", "low", "mid", "high", "premium", "luxury"]

class RecommendationEngine:
    def __init__(self):
        self._lock = threading.Lock()
        self._product_df: Optional[pd.DataFrame] = None
        self._feature_matrix: Optional[np.ndarray] = None
        self._encoder: Optional[OneHotEncoder] = None
        self._product_ids: Optional[List[int]] = None

    def build_product_cache(self) -> None:
        response = supabase.table("products").select("*").execute()
        products = response.data
        if not products:
            logger.warning("No products found — recommendation cache is empty.")
            return

        rows = []
        for p in products:
            # Handle potentially None prices
            price = p.get("price") or 0.0
            price_bucket = pd.cut(
                [float(price)],
                bins=PRICE_BINS,
                labels=PRICE_LABELS,
                right=False,
            )[0]
            rows.append({
                "product_id": p["id"],
                "category":   p.get("category") or "Unknown",
                "brand":      p.get("brand") or "Unknown",
                "color":      p.get("color") or "Unknown",
                "size":       p.get("size") or "Unknown",
                "price_bucket": str(price_bucket),
            })

        df = pd.DataFrame(rows)
        cat_cols = ["category", "brand", "color", "size", "price_bucket"]

        encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        matrix = encoder.fit_transform(df[cat_cols])

        with self._lock:
            self._product_df = df
            self._feature_matrix = matrix.astype(np.float32)
            self._encoder = encoder
            self._product_ids = df["product_id"].tolist()

        logger.info("Product feature cache built: %d products, %d features",
                    len(products), matrix.shape[1])

    def invalidate_user_cache(self, user_id: str) -> None:
        pass

    def invalidate_product_cache(self) -> None:
        self.build_product_cache()

    def recommend(self, user_id: str, n: int = 10) -> List[int]:
        with self._lock:
            if self._feature_matrix is None or len(self._product_ids) == 0:
                return self._cold_start(n)

            product_ids = list(self._product_ids)
            feature_matrix = self._feature_matrix.copy()
            encoder = self._encoder

        user_vector = self._build_user_vector(user_id, encoder, product_ids, feature_matrix)

        if user_vector is None:
            return self._cold_start(n)

        seen_ids = self._get_seen_product_ids(user_id)
        scores = cosine_similarity(user_vector.reshape(1, -1), feature_matrix)[0]

        ranked = sorted(
            ((score, pid) for score, pid in zip(scores, product_ids) if pid not in seen_ids),
            key=lambda x: x[0],
            reverse=True,
        )
        return [pid for _, pid in ranked[:n]]

    def _build_user_vector(
        self,
        user_id: str,
        encoder: OneHotEncoder,
        product_ids: List[int],
        feature_matrix: np.ndarray,
    ) -> Optional[np.ndarray]:
        pid_to_idx = {pid: i for i, pid in enumerate(product_ids)}
        now = datetime.now(timezone.utc)

        weighted_vectors: List[np.ndarray] = []
        weights: List[float] = []

        # Purchases
        purchases = supabase.table("purchase_history").select("*").eq("user_id", user_id).execute().data
        for ph in purchases:
            pid = ph["product_id"]
            if pid not in pid_to_idx:
                continue
            w = INTERACTION_WEIGHTS["purchase"] * self._recency_factor(ph["purchase_date"], now)
            weighted_vectors.append(feature_matrix[pid_to_idx[pid]] * w)
            weights.append(w)

        # Ratings
        ratings = supabase.table("ratings").select("*").eq("user_id", user_id).execute().data
        for r in ratings:
            pid = r["product_id"]
            if pid not in pid_to_idx:
                continue
            key = "rating_hi" if r["rating"] >= 4 else ("rating_lo" if r["rating"] <= 2 else None)
            if key is None:
                continue
            w = INTERACTION_WEIGHTS[key] * self._recency_factor(r["created_at"], now)
            weighted_vectors.append(feature_matrix[pid_to_idx[pid]] * w)
            weights.append(w)

        # Wishlist
        wishlists = supabase.table("wishlist").select("*").eq("user_id", user_id).execute().data
        for wl in wishlists:
            pid = wl["product_id"]
            if pid not in pid_to_idx:
                continue
            w = INTERACTION_WEIGHTS["wishlist"] * self._recency_factor(wl["created_at"], now)
            weighted_vectors.append(feature_matrix[pid_to_idx[pid]] * w)
            weights.append(w)

        # Interactions
        interactions = supabase.table("interactions").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(200).execute().data
        for intr in interactions:
            pid = intr["product_id"]
            if pid not in pid_to_idx:
                continue
            key = intr["interaction_type"]
            if key == "search":
                key = "view"
            w = INTERACTION_WEIGHTS.get(key, 1.0) * self._recency_factor(intr["created_at"], now)
            weighted_vectors.append(feature_matrix[pid_to_idx[pid]] * w)
            weights.append(w)

        if not weighted_vectors:
            return None

        total_weight = sum(weights)
        if total_weight == 0:
            return None

        stacked = np.array(weighted_vectors)
        user_vec = stacked.sum(axis=0) / total_weight
        return user_vec.astype(np.float32)

    @staticmethod
    def _recency_factor(ts_str: str, now: datetime) -> float:
        if not ts_str:
            return 1.0
        try:
            # Handle Supabase timestamptz format e.g. "2024-03-01T12:00:00+00:00"
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        except ValueError:
            return 1.0
        
        days_ago = max(0.0, (now - ts).total_seconds() / 86400)
        return 2 ** (-days_ago / RECENCY_HALF_LIFE_DAYS)

    @staticmethod
    def _get_seen_product_ids(user_id: str) -> set:
        purchases = supabase.table("purchase_history").select("product_id").eq("user_id", user_id).execute().data
        return {p["product_id"] for p in purchases}

    @staticmethod
    def _cold_start(n: int) -> List[int]:
        # Simple cold start: get most highly rated products
        ratings = supabase.table("ratings").select("product_id, rating").execute().data
        if not ratings:
            products = supabase.table("products").select("id").limit(n).execute().data
            return [p["id"] for p in products]

        scores = {}
        counts = {}
        for r in ratings:
            pid = r["product_id"]
            scores[pid] = scores.get(pid, 0) + r["rating"]
            counts[pid] = counts.get(pid, 0) + 1
        
        avg_scores = {pid: scores[pid] / counts[pid] for pid in scores}
        sorted_pids = sorted(avg_scores.keys(), key=lambda pid: avg_scores[pid], reverse=True)
        
        if len(sorted_pids) < n:
            products = supabase.table("products").select("id").limit(n).execute().data
            for p in products:
                if p["id"] not in sorted_pids:
                    sorted_pids.append(p["id"])
                    
        return sorted_pids[:n]

recommender = RecommendationEngine()

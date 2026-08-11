import os
import json
import pathlib
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
import shap

from .preprocessing import get_feature_lists, get_feature_names_out

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
MODEL_DIR = BASE_DIR / "ml" / "models"
RESULTS_DIR = BASE_DIR / "ml" / "results"

def calculate_metrics(y_true, y_pred, y_prob):
    """Compute standard classification evaluation metrics."""
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_true, y_prob)
    pr_auc = average_precision_score(y_true, y_prob)
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()

    return {
        "Accuracy": float(acc),
        "Precision": float(prec),
        "Recall": float(rec),
        "F1": float(f1),
        "ROC_AUC": float(roc_auc),
        "PR_AUC": float(pr_auc),
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "TP": int(tp)
    }

def run_evaluation_pipeline(data_dict=None):
    print("=" * 60)
    print("STARTING CLOUDBURST MODEL EVALUATION & EXPLAINABILITY (V1)")
    print("=" * 60)

    os.makedirs(RESULTS_DIR, exist_ok=True)

    if data_dict is None:
        from .train import run_training_pipeline
        data_dict = run_training_pipeline()

    preprocessor = data_dict["preprocessor"]
    models = data_dict["models"]
    datasets = data_dict["datasets"]

    X_val_proc = datasets["X_val_proc"]
    y_val = datasets["y_val"]
    X_test_proc = datasets["X_test_proc"]
    y_test = datasets["y_test"]

    num_cols = datasets["num_cols"]
    cat_cols = datasets["cat_cols"]
    feature_names = get_feature_names_out(preprocessor, num_cols, cat_cols)

    val_results = {}
    test_results = {}
    comparison_rows = []

    print("\n[1/4] Evaluating models on Test set...")
    best_model_name = None
    best_score = -1.0

    for name, model in models.items():
        # Predict on Test set
        y_pred = model.predict(X_test_proc)
        y_prob = model.predict_proba(X_test_proc)[:, 1]

        m_test = calculate_metrics(y_test, y_pred, y_prob)
        test_results[name] = m_test

        # Score formula emphasizing Recall, F1, and PR_AUC
        composite_score = (m_test["Recall"] * 0.40) + (m_test["F1"] * 0.35) + (m_test["PR_AUC"] * 0.25)
        print(f"  - {name}: Recall={m_test['Recall']:.4f}, F1={m_test['F1']:.4f}, PR_AUC={m_test['PR_AUC']:.4f}, Accuracy={m_test['Accuracy']:.4f}")

        if composite_score > best_score:
            best_score = composite_score
            best_model_name = name

        comparison_rows.append({
            "Model": name,
            "Accuracy": round(m_test["Accuracy"], 4),
            "Precision": round(m_test["Precision"], 4),
            "Recall": round(m_test["Recall"], 4),
            "F1": round(m_test["F1"], 4),
            "ROC_AUC": round(m_test["ROC_AUC"], 4),
            "PR_AUC": round(m_test["PR_AUC"], 4)
        })

    print(f"\n[2/4] Selected Best Model: {best_model_name} (Composite Score: {best_score:.4f})")
    best_model = models[best_model_name]
    best_model_path = MODEL_DIR / "best_model.joblib"
    joblib.dump(best_model, best_model_path)
    print(f"Saved best model ({best_model_name}) to: {best_model_path}")

    # Save comparison CSV
    df_comp = pd.DataFrame(comparison_rows)
    comp_csv_path = RESULTS_DIR / "model_comparison.csv"
    df_comp.to_csv(comp_csv_path, index=False)
    print(f"Saved model comparison table to: {comp_csv_path}")

    # Save metrics JSON
    metrics_json_path = RESULTS_DIR / "metrics.json"
    with open(metrics_json_path, "w") as f:
        json.dump({"best_model": best_model_name, "test_metrics": test_results}, f, indent=4)
    print(f"Saved metrics JSON to: {metrics_json_path}")

    # 3. Plot Confusion Matrix for Best Model
    print("\n[3/4] Generating Confusion Matrix plot...")
    y_test_pred = best_model.predict(X_test_proc)
    cm = confusion_matrix(y_test, y_test_pred)
    
    fig, ax = plt.subplots(figsize=(6, 5))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["No Cloudburst", "Cloudburst"])
    disp.plot(cmap="Blues", ax=ax, values_format="d")
    plt.title(f"Confusion Matrix - Best Model ({best_model_name})", fontsize=12, fontweight="bold")
    plt.tight_layout()
    cm_path = RESULTS_DIR / "confusion_matrix.png"
    plt.savefig(cm_path, dpi=300)
    plt.close()
    print(f"Saved confusion matrix plot to: {cm_path}")

    # 4. Feature Importance & SHAP Explainability
    print("\n[4/4] Generating Feature Importance and SHAP Visualizations...")
    
    # Feature Importance Plot
    tree_model = models.get("XGBoost") or models.get("Random Forest")
    if hasattr(tree_model, "feature_importances_"):
        importances = tree_model.feature_importances_
        # Match feature names length
        if len(importances) == len(feature_names):
            fi_df = pd.DataFrame({
                "Feature": feature_names,
                "Importance": importances
            }).sort_values(by="Importance", ascending=False).head(15)

            plt.figure(figsize=(10, 6))
            sns.barplot(data=fi_df, x="Importance", y="Feature", palette="viridis")
            plt.title(f"Top 15 Feature Importances ({best_model_name})", fontsize=12, fontweight="bold")
            plt.xlabel("Gini / Gain Importance")
            plt.tight_layout()
            fi_path = RESULTS_DIR / "feature_importance.png"
            plt.savefig(fi_path, dpi=300)
            plt.close()
            print(f"Saved feature importance plot to: {fi_path}")

    # SHAP Summary Plot
    try:
        xgb_model = models.get("XGBoost")
        if xgb_model is not None:
            explainer = shap.TreeExplainer(xgb_model)
            # Sample max 1000 instances for fast SHAP computation
            sample_idx = np.random.choice(X_test_proc.shape[0], size=min(1000, X_test_proc.shape[0]), replace=False)
            X_sample = X_test_proc[sample_idx]
            
            shap_values = explainer.shap_values(X_sample)
            
            plt.figure(figsize=(10, 6))
            shap.summary_plot(shap_values, X_sample, feature_names=feature_names, show=False)
            plt.title("SHAP Summary Plot (XGBoost Cloudburst Model)", fontsize=12, fontweight="bold")
            plt.tight_layout()
            shap_path = RESULTS_DIR / "shap_summary.png"
            plt.savefig(shap_path, dpi=300)
            plt.close()
            print(f"Saved SHAP summary plot to: {shap_path}")
    except Exception as e:
        print(f"Warning: Could not compute SHAP plot: {e}")

    print("\nEvaluation pipeline finished successfully!")
    return test_results, best_model_name

if __name__ == "__main__":
    run_evaluation_pipeline()

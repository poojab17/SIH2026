import sys
import pathlib

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from ml.src.train import run_training_pipeline
from ml.src.evaluate import run_evaluation_pipeline
from ml.src.predict import predict

def main():
    print("\n" + "="*70)
    print("      RUNNING CLOUDBURST PREDICTION END-TO-END ML PIPELINE")
    print("="*70 + "\n")

    # 1. Run Training
    data_dict = run_training_pipeline()

    # 2. Run Evaluation
    test_results, best_model_name = run_evaluation_pipeline(data_dict)

    # 3. Test Sample Prediction
    print("\n" + "="*70)
    print("      TESTING INFERENCE PREDICTION FUNCTION")
    print("="*70 + "\n")

    sample_input = {
        "MinimumTemp": 24.5,
        "MaximumTemp": 31.2,
        "Rainfall": 42.5,
        "WindGustSpeed": 35.0,
        "WindSpeed9am": 18.0,
        "WindSpeed3pm": 24.0,
        "Humidity9am": 82.0,
        "Humidity3pm": 94.0,
        "Pressure9am": 997.5,
        "Pressure3pm": 995.8,
        "Cloud9am": 8.0,
        "Cloud3pm": 9.0,
        "Temp9am": 27.0,
        "Temp3pm": 29.5
    }

    prediction_output = predict(sample_input)
    print("Sample Weather Input Payload:")
    print(sample_input)
    print("\nML Model Output Prediction JSON:")
    print(prediction_output)
    print("\n" + "="*70)
    print("      ML PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()

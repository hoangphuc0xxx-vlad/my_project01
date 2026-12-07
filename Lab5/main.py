from contextlib import asynccontextmanager
import os
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from schemas import IrisFeatures, PredictResponse

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_PATH = BASE_DIR / "models" / "iris_model.joblib"
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def load_ml_model(model_path: Path) -> tuple[dict | None, str | None]:
    """Load mô hình ML từ file .joblib và trả về thông báo lỗi nếu thất bại."""
    if not model_path.exists():
        msg = f"Không tìm thấy file model tại: {model_path}. Hãy chạy 'python train_model.py' trước."
        print(f"[WARNING] {msg}")
        return None, msg
    try:
        bundle = joblib.load(model_path)
        if not isinstance(bundle, dict) or "model" not in bundle:
            raise ValueError("File model không đúng định dạng bundle {'model', 'target_names'}.")
        print(f"[INFO] Đã load model ML thành công từ: {model_path}")
        return bundle, None
    except Exception as exc:
        msg = f"Lỗi khi load model từ {model_path}: {exc}"
        print(f"[ERROR] {msg}")
        return None, msg


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH)))
    bundle, load_error = load_ml_model(model_path)
    app.state.model_bundle = bundle
    app.state.model_load_error = load_error
    yield


app = FastAPI(title="ITA203 - Lab 5: Machine Learning API & SSR", lifespan=lifespan)


def _run_prediction(features: IrisFeatures) -> PredictResponse:
    """Tiền xử lý đầu vào và gọi model.predict()."""
    bundle = getattr(app.state, "model_bundle", None)
    if bundle is None:
        detail = getattr(app.state, "model_load_error", None) or "Model chưa sẵn sàng."
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)

    model = bundle["model"]
    target_names = bundle["target_names"]

    # Tiền xử lý: chuyển 4 thuộc tính thành mảng 2D theo đúng thứ tự đặc trưng
    input_vector = [[
        float(features.sepal_length),
        float(features.sepal_width),
        float(features.petal_length),
        float(features.petal_width),
    ]]
    predicted_class = int(model.predict(input_vector)[0])
    probs_raw = model.predict_proba(input_vector)[0]
    probabilities = {
        str(label): round(float(prob), 4)
        for label, prob in zip(target_names, probs_raw)
    }
    return PredictResponse(
        predicted_class=predicted_class,
        predicted_label=str(target_names[predicted_class]),
        probabilities=probabilities,
    )


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/predict")


@app.get("/predict", response_class=HTMLResponse)
def show_predict_form(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="predict_form.html",
        context={
            "form_data": None,
            "result": None,
            "error": getattr(app.state, "model_load_error", None),
        },
    )


@app.post("/api/predict", response_model=PredictResponse)
def predict_json(payload: IrisFeatures):
    """Endpoint JSON thuần (dễ thử trực tiếp trên Swagger UI)."""
    return _run_prediction(payload)


@app.post("/predict")
async def predict(request: Request):
    """
    Hỗ trợ cả 2 chế độ:
    - Bài 2 (API JSON): gửi Content-Type application/json -> trả JSON kết quả dự đoán.
    - Bài 3 (SSR Form): gửi HTML form -> render lại predict_form.html kèm kết quả/lỗi.
    """
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            body = await request.json()
            features = IrisFeatures(**body)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors())
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON payload")
        result = _run_prediction(features)
        return JSONResponse(content=result.model_dump())

    form = await request.form()
    form_data = {
        "sepal_length": form.get("sepal_length", ""),
        "sepal_width": form.get("sepal_width", ""),
        "petal_length": form.get("petal_length", ""),
        "petal_width": form.get("petal_width", ""),
    }
    try:
        features = IrisFeatures(**form_data)
        result = _run_prediction(features)
        return templates.TemplateResponse(
            request=request,
            name="predict_form.html",
            context={"form_data": form_data, "result": result, "error": None},
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="predict_form.html",
            context={
                "form_data": form_data,
                "result": None,
                "error": f"Dữ liệu không hợp lệ: {exc.errors()[0]['msg']}",
            },
            status_code=422,
        )
    except HTTPException as exc:
        return templates.TemplateResponse(
            request=request,
            name="predict_form.html",
            context={"form_data": form_data, "result": None, "error": exc.detail},
            status_code=exc.status_code,
        )
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="predict_form.html",
            context={"form_data": form_data, "result": None, "error": f"Lỗi xử lý dự đoán: {exc}"},
            status_code=500,
        )

"""Embed trained model weights in the web page so it also runs without a server (demo mode)."""
import json
import joblib
from triage import config, registry

def main():
    out = {}
    for name, v in registry.load()["versions"].items():
        scaler, clf = joblib.load(config.MODELS / name / "model.joblib")
        out[name] = {"mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(),
                     "coef": clf.coef_.tolist(), "intercept": clf.intercept_.tolist(),
                     "gates": v["gates"], "trained_by": v["trained_by"],
                     "data": v["lineage"]["data_sha256"][:12], "model": v["lineage"]["model_sha256"][:12]}
    html = (config.ROOT / "static" / "template.html").read_text()
    (config.ROOT / "static" / "index.html").write_text("<!doctype html>\n" + html.replace("/*MODELS*/null", json.dumps(out)))
    print("built static/index.html with", list(out))

if __name__ == "__main__":
    main()

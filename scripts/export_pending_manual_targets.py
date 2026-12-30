"""Exporta SOLO id+URL+camino (nada de nombre/empresa/why/estrategia) de los contactos
manuales pendientes de identificar, a data/cache/pending_manual_targets.json — el único
fichero de Reach que se sincroniza con el repo de la nube, para que la rutina en la nube
pueda identificarlos sin que el resto de tu estrategia salga de tu Mac.

Los contactos manuales viven en Supabase (net_targets, origin='manual').
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import store  # noqa: E402

PENDING_EXPORT_PATH = ROOT / "data" / "cache" / "pending_manual_targets.json"


def export_pending():
    pending = [
        {"id": m["id"], "linkedin_url": m["linkedin_url"], "camino": m.get("camino")}
        for m in store.load_targets(origin="manual") if m.get("needs_enrichment")
    ]
    PENDING_EXPORT_PATH.write_text(json.dumps(pending, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(pending)


if __name__ == "__main__":
    n = export_pending()
    print(f"{n} contactos pendientes exportados a {PENDING_EXPORT_PATH}")

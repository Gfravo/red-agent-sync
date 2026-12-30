"""Lee data/cache/manual_target_enrichment.json (resultado de la rutina en la nube,
tras git pull) y aplica nombre/empresa/cargo a los contactos manuales en Supabase
(net_targets). Luego vacía los ficheros de sincronización para que el día siguiente
solo se reprocesen los pendientes nuevos.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import store  # noqa: E402

PENDING_EXPORT_PATH = ROOT / "data" / "cache" / "pending_manual_targets.json"
ENRICHMENT_RESULT_PATH = ROOT / "data" / "cache" / "manual_target_enrichment.json"


def merge():
    if not ENRICHMENT_RESULT_PATH.exists():
        return 0
    enrichment = json.loads(ENRICHMENT_RESULT_PATH.read_text(encoding="utf-8"))
    if not enrichment:
        return 0

    by_id = {m["id"]: m for m in store.load_targets(origin="manual")}
    applied = 0
    for item in enrichment:
        target = by_id.get(item["id"])
        if not target:
            continue
        store.update_target(
            item["id"],
            name=item.get("name") or target["name"],
            firm=item.get("firm") or target["firm"],
            role=item.get("role") or target.get("role", ""),
            needs_enrichment=False,
        )
        applied += 1

    # Limpia los ficheros de sincronización: lo aplicado ya no necesita estar en el repo.
    PENDING_EXPORT_PATH.write_text("[]", encoding="utf-8")
    ENRICHMENT_RESULT_PATH.write_text("[]", encoding="utf-8")
    return applied


if __name__ == "__main__":
    n = merge()
    print(f"{n} contactos manuales actualizados en Supabase.")

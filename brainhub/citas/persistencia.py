"""Persistencia frugal de citas semánticas en DuckDB (vía CLI, sin módulo Python)."""
import json
import os
import subprocess
import uuid
from typing import List, Dict, Optional

def persistir_citas_db(
    citas: List[Dict], 
    video_id: str,
    db_path: Optional[str] = None
) -> int:
    """
    Persiste citas extraídas en DuckDB vía CLI (subprocess).
    Sigue el patrón canónico del proyecto (línea 1010 de analisis_completo_v6.5.py).
    
    Args:
        citas: Lista de dicts con estructura {'score', 'texto', 'chunk_id', 'desglose'}
        video_id: ID del video (11 chars YouTube o nombre completo)
        db_path: Ruta de la DB (default: env var BRAINHUB_DB o ruta canónica)
    
    Returns:
        Número de citas persistidas
    """
    if not citas:
        return 0
    
    if db_path is None:
        db_path = os.environ.get('BRAINHUB_DB', '/sdcard/Download/analisis_consolidado.duckdb')
    
    # Construir INSERTs con columnas explícitas (creado_en usa DEFAULT)
    sql_inserts = []
    for i, cita in enumerate(citas):
        cita_id = f"{video_id}_cita_{i}_{uuid.uuid4().hex[:8]}"
        chunk_id = cita.get('chunk_id') or ''
        texto = cita['texto'].replace("'", "''")  # Escape mínimo
        score = cita['score']
        desglose = json.dumps(cita.get('desglose', {})).replace("'", "''")
        
        sql_inserts.append(
            f"INSERT OR REPLACE INTO citas_semanticas "
            f"(cita_id, video, chunk_id, texto, score, desglose_score) VALUES "
            f"('{cita_id}', '{video_id}', '{chunk_id}', '{texto}', {score}, '{desglose}');"
        )
    
    # Ejecutar en lote vía CLI (patrón canónico, con verificación de errores)
    result = subprocess.run(
        ['duckdb', db_path],
        input='\n'.join(sql_inserts),
        capture_output=True, text=True, timeout=30
    )
    
    if result.returncode != 0:
        print(f"  ⚠️  Error DuckDB: {result.stderr[:300]}")
        return 0
    
    print(f"  💾 {len(sql_inserts)} citas persistidas en DuckDB")
    return len(sql_inserts)
